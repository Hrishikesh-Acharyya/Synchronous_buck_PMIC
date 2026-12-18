# Differential run of `fault_LED`

Seeds 1, 2, 3, 4 of 1, 2, 3, 4, 4000 clocks each after the opening reset. 79735 output values compared, 335 left undefined by the model (None). Parameters as built: LED_BLINK_HALF_CLKS=4 BLINK_W=3. Harness time 2.2 s.

| Class | Output | Clocks diverging | Episodes | Seeds | First (seed, clock) |
|---|---|---:|---:|---|---|
| `Green_LED/model0_rtl1` | Green_LED | 1343 | 43 | 1, 2, 3, 4 | 1, 741 |
| `Red_LED1/model0_rtl1` | Red_LED1 | 747 | 747 | 1, 2, 3, 4 | 1, 484 |
| `Red_LED1/model1_rtl0` | Red_LED1 | 749 | 749 | 1, 2, 3, 4 | 1, 488 |

## `Green_LED/model0_rtl1`

The onset of each of the first 10 episodes, with the clocks before it.

Seed 1, clock 741: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=1 run_active=0 pgood=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 733 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 734 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 735 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 736 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 737 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 738 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 739 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 740 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 1407: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1399 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 1400 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 1401 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 1402 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 1403 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1404 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1405 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1406 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 1527: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=1 run_active=0 pgood=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1519 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 1520 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 1521 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 1522 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 1523 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1524 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1525 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1526 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 1559: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1551 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1552 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1553 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1554 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1555 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=1 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 1556 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=None pgood_LED=None Red_LED1=None Red_LED2=None Red_LED3=None |
| 1557 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=None pgood_LED=None Red_LED1=None Red_LED2=None Red_LED3=None |
| 1558 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=None pgood_LED=None Red_LED1=None Red_LED2=None Red_LED3=None |

Seed 1, clock 1600: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1592 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 1593 | otp_state=1 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=1 Red_LED3=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=1 Red_LED3=1 |
| 1594 | otp_state=1 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=1 Red_LED3=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=1 Red_LED3=1 |
| 1595 | otp_state=1 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=1 Red_LED3=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=1 Red_LED3=1 |
| 1596 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=1 rst_n=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=1 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 1597 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 1598 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 1599 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |

Seed 1, clock 2341: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2333 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=None pgood_LED=None Red_LED1=None Red_LED2=None Red_LED3=None |
| 2334 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=None pgood_LED=None Red_LED1=None Red_LED2=None Red_LED3=None |
| 2335 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 2336 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 2337 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 2338 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 2339 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 2340 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 2428: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 2420 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 2421 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 2422 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 2423 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 2424 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 2425 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 2426 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |
| 2427 | otp_state=0 uvlo_state=1 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=1 |

Seed 1, clock 3871: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 3863 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 3864 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 3865 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 3866 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=2 ss_active=1 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 3867 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 3868 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 3869 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 3870 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 3923: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 3915 | otp_state=1 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 |
| 3916 | otp_state=1 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 |
| 3917 | otp_state=1 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 |
| 3918 | otp_state=1 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 |
| 3919 | otp_state=1 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 |
| 3920 | otp_state=1 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 |
| 3921 | otp_state=1 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 |
| 3922 | otp_state=1 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=1 Red_LED3=0 |

Seed 2, clock 119: model Green_LED=0, RTL Green_LED=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=1 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 111 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 112 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 113 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 114 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 115 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 116 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 117 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 118 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |


## `Red_LED1/model0_rtl1`

The onset of each of the first 10 episodes, with the clocks before it.

Seed 1, clock 484: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 476 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 477 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 478 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 479 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 480 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 481 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 482 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 483 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 492: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 484 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 485 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 486 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 487 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 488 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 489 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 490 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 491 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 500: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 492 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 493 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 494 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 495 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 496 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 497 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 498 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 499 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 508: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 500 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 501 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 502 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 503 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 504 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 505 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 506 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 507 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 516: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 508 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 509 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 510 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 511 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 512 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 513 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 514 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 515 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 524: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 516 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 517 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 518 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 519 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 520 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 521 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 522 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 523 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 644: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 636 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=1 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 637 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 638 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 639 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 640 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 641 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 642 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 643 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 652: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 644 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 645 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 646 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 647 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 648 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 649 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 650 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 651 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 660: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 652 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 653 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 654 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 655 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 656 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 657 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 658 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 659 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 668: model Red_LED1=0, RTL Red_LED1=1; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 660 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 661 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 662 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 663 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 664 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 665 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 666 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 667 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |


## `Red_LED1/model1_rtl0`

The onset of each of the first 10 episodes, with the clocks before it.

Seed 1, clock 488: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 480 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=0 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 481 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 482 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 483 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 484 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 485 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 486 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 487 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 496: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 488 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 489 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 490 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 491 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 492 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 493 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 494 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 495 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 504: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 496 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 497 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 498 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 499 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 500 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 501 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 502 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 503 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 512: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 504 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 505 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 506 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 507 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 508 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 509 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 510 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 511 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 520: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 512 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 513 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 514 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 515 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 516 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 517 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 518 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 519 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=1 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 640: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 632 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=1 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 633 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=1 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 634 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=1 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 635 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=1 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 636 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=1 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 637 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 638 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 639 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 648: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 640 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 641 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 642 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 643 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 644 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 645 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=0 pgood=0 rst_n=1 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=0 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 646 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 647 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 656: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 648 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 649 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 650 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 651 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 652 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 653 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 654 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 655 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 664: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 656 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 657 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 658 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 659 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 660 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 661 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 662 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 663 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

Seed 1, clock 672: model Red_LED1=1, RTL Red_LED1=0; inputs otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 664 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 665 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 666 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 667 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 |
| 668 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=1 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 669 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 670 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |
| 671 | otp_state=0 uvlo_state=0 latch_state=0 latch_assert=0 strike_level=3 ss_active=0 run_active=1 pgood=0 rst_n=1 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 | Green_LED=1 pgood_LED=0 Red_LED1=0 Red_LED2=0 Red_LED3=0 |

