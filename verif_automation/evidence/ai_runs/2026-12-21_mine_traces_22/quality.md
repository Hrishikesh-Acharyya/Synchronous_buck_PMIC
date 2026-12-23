# Trace quality for `timestamp`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 156 | 147 | 9 | 2 | PRESCALE_VAL=5, TIMESTAMP_W=4, PRESCALAR_W=3 |
| shadow | shadow | 1-4 | 4000 | 16010 | 15983 | 27 | 11 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |
| shadow_r2 | shadow | 5-8 | 8000 | 32012 | 31947 | 65 | 23 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |
| shadow_r3 | shadow | 9-12 | 16000 | 64016 | 63947 | 69 | 24 | PRESCALE_VAL=5, TIMESTAMP_W=6, PRESCALAR_W=3 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 4 traces, 112194 clocks, 112024 counted, 60 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 162 distinct features reached.

## Saturation

Stopped: saturated: 2 round(s) in a row added no new feature (stopped after round 3). 4 trace(s), 112194 clocks, 162 features, in 33.8 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 60 | 60 | prescalar[0] fall; prescalar[1] fall; prescalar[2] fall; timestamp_ms[0] fall |
| 1 | shadow | 1-4 | 4000 | 102 | 162 | timestamp_ms[4] fall; timestamp_ms[5] fall; timestamp_ms max 63; timestamp_ms[4] rise |
| 2 | shadow_r2 | 5-8 | 8000 | 0 | 162 | - |
| 3 | shadow_r3 | 9-12 | 16000 | 0 | 162 | - |

## Signals

The traces' builds give `timestamp_ms` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `timestamp_ms` | output | 4, 6 | 64 | 0 | 63 | 22365 | testbench 0.18367, shadow 0.19959, shadow_r2 0.19955, shadow_r3 0.19974 |
| `prescalar` | internal | 3 | 5 | 0 | 4 | 111960 | testbench 0.97959, shadow 0.99925, shadow_r2 0.99925, shadow_r3 0.99961 |

## State registers and small registers

### `timestamp_ms` - a small register (a state or a count)

Reached (clocks in each): 0 1934, 1 1926, 2 1920, 3 1915, 4 1910, 5 1905, 6 1905, 7 1900, 8 1891, 9 1886, 10 1885, 11 1880, 12 1880, 13 1868, 14 1865, 15 1862, 16 1844, 17 1836, 18 1825, 19 1824, 20 1820, 21 1810, 22 1806, 23 1802, 24 1791, 25 1777, 26 1770, 27 1770, 28 1767, 29 1750, 30 1740, 31 1731, 32 1718, 33 1715, 34 1711, 35 1705, 36 1705, 37 1702, 38 1688, 39 1682, 40 1680, 41 1671, 42 1670, 43 1670, 44 1670, 45 1664, 46 1656, 47 1653, 48 1648, 49 1640, 50 1640, 51 1640, 52 1636, 53 1635, 54 1635, 55 1633, 56 1628, 57 1625, 58 1621, 59 1620, 60 1620, 61 1618, 62 1615, 63 1615.
Steps seen: 0->1 (386), 1->2 (384), 2->3 (384), 3->4 (382), 4->5 (381), 5->6 (381), 6->7 (380), 7->8 (379), 8->9 (378), 9->10 (377), 10->11 (376), 11->12 (376), 12->13 (376), 13->14 (373), 14->15 (373), 15->0 (1), 15->16 (369), 16->17 (368), 17->18 (365), 18->19 (365), 19->20 (364), 20->21 (362), 21->22 (362), 22->23 (361), 23->24 (360), 24->25 (356), 25->26 (354), 26->27 (354), 27->28 (354), 28->29 (352), 29->30 (348), 30->31 (347), 31->32 (344), 32->33 (343), 33->34 (343), 34->35 (341), 35->36 (341), 36->37 (341), 37->38 (338), 38->39 (337), 39->40 (336), 40->41 (335), 41->42 (334), 42->43 (334), 43->44 (334), 44->45 (333), 45->46 (332), 46->47 (331), 47->48 (330), 48->49 (328), 49->50 (328), 50->51 (328), 51->52 (328), 52->53 (327), 53->54 (327), 54->55 (327), 55->56 (326), 56->57 (325), 57->58 (325), 58->59 (324), 59->60 (324), 60->61 (324), 61->62 (323), 62->63 (323), 63->0 (323).
Reached in the testbench traces: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15.
Reached in the shadow traces: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63.

### `prescalar` - a small register (a state or a count)

Reached (clocks in each): 0 22429, 1 22413, 2 22409, 3 22394, 4 22379.
Steps seen: 0->1 (22413), 1->2 (22409), 2->3 (22394), 3->4 (22379), 4->0 (22365).
Reached in the testbench traces: 0, 1, 2, 3, 4.
Reached in the shadow traces: 0, 1, 2, 3, 4.

## What the traces cannot speak about

- Reached only by the testbench, in no trace of the other kind (1): step timestamp_ms 15 0.
- Reached only by the shadow stimulus, in no trace of the other kind (98): max timestamp_ms 63; step timestamp_ms 15 16; step timestamp_ms 16 17; step timestamp_ms 17 18; step timestamp_ms 18 19; step timestamp_ms 19 20; step timestamp_ms 20 21; step timestamp_ms 21 22; step timestamp_ms 22 23; step timestamp_ms 23 24; step timestamp_ms 24 25; step timestamp_ms 25 26; ....
