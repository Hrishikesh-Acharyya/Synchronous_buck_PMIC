# Differential run of `pgood_gen`

Seeds 1, 2, 3, 4 of 1, 2, 3, 4, 2000 clocks each after the opening reset. 7986 output values compared, 27 left undefined by the model (None). Parameters as built: PGOOD_DELAY_CYCLES=4 PGOOD_DELAY_W=3. Harness time 1.0 s.

| Class | Output | Clocks diverging | Episodes | Seeds | First (seed, clock) |
|---|---|---:|---:|---|---|
| `PGOOD/model0_rtl1` | PGOOD | 176 | 12 | 1, 2, 3, 4 | 1, 789 |

## `PGOOD/model0_rtl1`

The onset of each of the first 10 episodes, with the clocks before it.

Seed 1, clock 789: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 781 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 782 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 783 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 784 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 785 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 786 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 787 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 788 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 1, clock 1298: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1290 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1291 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1292 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1293 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1294 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1295 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1296 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1297 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 1, clock 1744: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1736 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1737 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1738 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1739 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1740 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1741 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1742 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1743 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 2, clock 338: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 330 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 331 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 332 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 333 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 334 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 335 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 336 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 337 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 2, clock 1063: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1055 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1056 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1057 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1058 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1059 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1060 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1061 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1062 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 2, clock 1559: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1551 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1552 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1553 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1554 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1555 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1556 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1557 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1558 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 3, clock 89: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 81 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 82 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 83 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 84 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 85 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 86 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 87 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 88 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 3, clock 592: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 584 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 585 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 586 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 587 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 588 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 589 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 590 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 591 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 3, clock 1881: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1873 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1874 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1875 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1876 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1877 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1878 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1879 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1880 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

Seed 3, clock 1948: model PGOOD=0, RTL PGOOD=1; inputs pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1

| Clock | Inputs | RTL outputs | Model outputs |
|---:|---|---|---|
| 1940 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1941 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1942 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1943 | pwm_sync=0 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1944 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1945 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1946 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |
| 1947 | pwm_sync=1 pgood_comp=1 run_active=1 rst_n=1 | PGOOD=0 | PGOOD=0 |

