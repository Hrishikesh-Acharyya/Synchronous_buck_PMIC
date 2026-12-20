# Trace-mined candidates for `supervisor` - 2026-12-20 - commit ac29bab

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 13482 | 13479 | 3 | - |
| shadow | shadow seeds 1-4 | 16012 | 15945 | 67 | - |
| shadow_r2 | shadow seeds 5-8 | 32011 | 31906 | 105 | - |
| shadow_r3 | shadow seeds 9-12 | 64015 | 63837 | 178 | - |
| shadow_r4 | shadow seeds 13-16 | 128015 | 127708 | 307 | - |
| shadow_r5 | shadow seeds 17-20 | 128012 | 127693 | 319 | - |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 5). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `en_SW` (input, 1 bit), `spi_enable` (input, 1 bit), `OTP` (input, 1 bit), `UVLO` (input, 1 bit), `latch_state` (input, 1 bit), `latch_assert` (input, 1 bit), `SS_done` (input, 1 bit), `window_trip_SS` (input, 1 bit), `window_trip` (input, 1 bit), `hiccup_done` (input, 1 bit), `en` (output, 1 bit), `ss_active` (output, 1 bit), `run_active` (output, 1 bit), `hiccup_active` (output, 1 bit), `state_out` (output, 2 bit), `g_en` (internal, 1 bit), `next_state` (internal, 2 bit), `en_from_state` (internal, 1 bit).

State and small registers: `state_out` (enum), `next_state` (enum).

Left out as another name of the same value: `state` = `state_out`.

| Template | Candidates | Anomalies |
|---|---:|---:|
| onehot_group | 1 | 0 |
| past | 0 | 1 |
| implies | 24 | 0 |
| mutex | 6 | 0 |
| next | 11 | 3 |
| holds_until | 9 | 0 |
| changes_only_when | 3 | 0 |
| changes_with | 4 | 0 |
| changes_need_input | 1 | 0 |
| min_gap | 1 | 0 |
| transitions | 2 | 1 |
| **total** | 62 | 5 |

Not listed: 17 a contrapositive twin; 3 a mutex inside a listed one-hot group; 23 a weaker cause of a listed stability rule; 83 implied through another listed implication; 13 the contrapositive of a listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | onehot_group | `$onehot0({hiccup_active, run_active, ss_active})` | 380568 | `$onehot0({hiccup_active, run_active, ss_active})` |
| M2 | implies | `OTP -> (next_state == 2'd0)` | 23471 | not expressible: the checker has no next_state |
| M3 | implies | `UVLO -> (next_state == 2'd0)` | 17650 | not expressible: the checker has no next_state |
| M4 | implies | `latch_state -> (next_state == 2'd0)` | 22324 | not expressible: the checker has no next_state |
| M5 | implies | `latch_assert -> (next_state == 2'd0)` | 21542 | not expressible: the checker has no next_state |
| M6 | implies | `en -> g_en` | 130120 | not expressible: the checker has no g_en |
| M7 | implies | `en -> en_from_state` | 130120 | not expressible: the checker has no en_from_state |
| M8 | implies | `ss_active -> (state_out == 2'd1)` | 63083 | not expressible: the checker has no state_out |
| M9 | implies | `ss_active -> en_from_state` | 63083 | not expressible: the checker has no en_from_state |
| M10 | implies | `run_active -> (state_out == 2'd2)` | 69738 | not expressible: the checker has no state_out |
| M11 | implies | `run_active -> en_from_state` | 69738 | not expressible: the checker has no en_from_state |
| M12 | implies | `hiccup_active -> (state_out == 2'd3)` | 65713 | not expressible: the checker has no state_out |
| M13 | implies | `(state_out == 2'd0) -> !en_from_state` | 182034 | not expressible: the checker has no en_from_state, state_out |
| M14 | implies | `(state_out == 2'd1) -> ss_active` | 63083 | not expressible: the checker has no state_out |
| M15 | implies | `(state_out == 2'd1) -> en_from_state` | 63083 | not expressible: the checker has no en_from_state, state_out |
| M16 | implies | `(state_out == 2'd2) -> run_active` | 69738 | not expressible: the checker has no state_out |
| M17 | implies | `(state_out == 2'd2) -> en_from_state` | 69738 | not expressible: the checker has no en_from_state, state_out |
| M18 | implies | `(state_out == 2'd3) -> hiccup_active` | 65713 | not expressible: the checker has no state_out |
| M19 | implies | `(state_out == 2'd3) -> !en_from_state` | 65713 | not expressible: the checker has no en_from_state, state_out |
| M20 | implies | `g_en -> en_SW` | 244246 | not expressible: the checker has no g_en |
| M21 | implies | `g_en -> spi_enable` | 244246 | not expressible: the checker has no g_en |
| M22 | implies | `(next_state == 2'd0) -> !en` | 181830 | not expressible: the checker has no next_state |
| M23 | implies | `(next_state == 2'd1) -> !run_active` | 63144 | not expressible: the checker has no next_state |
| M24 | implies | `(next_state == 2'd2) -> en` | 69803 | not expressible: the checker has no next_state |
| M25 | implies | `!g_en -> (next_state == 2'd0)` | 136322 | not expressible: the checker has no g_en, next_state |
| M26 | mutex | `never OTP and en together` | 23471 | `!(OTP && en)` |
| M27 | mutex | `never UVLO and en together` | 17650 | `!(UVLO && en)` |
| M28 | mutex | `never en and latch_state together` | 22324 | `!(en && latch_state)` |
| M29 | mutex | `never en and latch_assert together` | 21542 | `!(en && latch_assert)` |
| M30 | mutex | `never en and hiccup_active together` | 65713 | `!(en && hiccup_active)` |
| M31 | mutex | `never en_from_state and hiccup_active together` | 65713 | not expressible: the checker has no en_from_state |
| M32 | next | `!en |=> !run_active` | 250182 | `$past(rst_n) && !en |=> !run_active` |
| M33 | next | `run_active |=> !ss_active` | 69673 | `$past(rst_n) && run_active |=> !ss_active` |
| M34 | next | `(state_out == 2'd0) |=> !hiccup_active` | 181851 | not expressible: the checker has no state_out |
| M35 | next | `(state_out == 2'd2) |=> !ss_active` | 69673 | not expressible: the checker has no state_out |
| M36 | next | `(next_state == 2'd0) |=> (state_out == 2'd0)` | 181644 | not expressible: the checker has no next_state, state_out |
| M37 | next | `(next_state == 2'd1) |=> ss_active` | 63083 | not expressible: the checker has no next_state |
| M38 | next | `(next_state == 2'd1) |=> (state_out == 2'd1)` | 63083 | not expressible: the checker has no next_state, state_out |
| M39 | next | `(next_state == 2'd2) |=> !ss_active` | 69739 | not expressible: the checker has no next_state |
| M40 | next | `(next_state == 2'd2) |=> !hiccup_active` | 69739 | not expressible: the checker has no next_state |
| M41 | next | `(next_state == 2'd3) |=> hiccup_active` | 65713 | not expressible: the checker has no next_state |
| M42 | next | `(next_state == 2'd3) |=> (state_out == 2'd3)` | 65713 | not expressible: the checker has no next_state, state_out |
| M43 | holds_until | `!en, once true, ends only on the clock after (next_state == 2'd1)` | 250448 (ends 11450) | not expressible: the checker has no next_state |
| M44 | holds_until | `!en, once true, ends only on the clock after !en_from_state` | 250448 (ends 11450) | not expressible: the checker has no en_from_state |
| M45 | holds_until | `!ss_active, once true, ends only on the clock after (next_state == 2'd1)` | 317485 (ends 12538) | not expressible: the checker has no next_state |
| M46 | holds_until | `!ss_active, once true, ends only on the clock after !en_from_state` | 317485 (ends 12538) | not expressible: the checker has no en_from_state |
| M47 | holds_until | `!run_active, once true, ends only on the clock after ss_active` | 310830 (ends 3294) | `$past(rst_n) && !run_active && !ss_active |=> !run_active` |
| M48 | holds_until | `!run_active, once true, ends only on the clock after (next_state == 2'd2)` | 310830 (ends 3294) | not expressible: the checker has no next_state |
| M49 | holds_until | `!hiccup_active, once true, ends only on the clock after (next_state == 2'd3)` | 314855 (ends 9713) | not expressible: the checker has no next_state |
| M50 | holds_until | `!hiccup_active, once true, ends only on the clock after en` | 314855 (ends 9713) | `$past(rst_n) && !hiccup_active && !en |=> !hiccup_active` |
| M51 | holds_until | `!en_from_state, once true, ends only on the clock after (next_state == 2'd1)` | 247747 (ends 12538) | not expressible: the checker has no en_from_state, next_state |
| M52 | changes_only_when | `en changes only on the clock after g_en` | 22777 | not expressible: the checker has no g_en |
| M53 | changes_only_when | `ss_active changes only on the clock after !run_active` | 25017 | `$past(rst_n) && run_active |=> $stable(ss_active)` |
| M54 | changes_only_when | `run_active changes only on the clock after en_from_state` | 6523 | not expressible: the checker has no en_from_state |
| M55 | changes_with | `run_active changes only on a clock where !ss_active` | 6523 | `($past(rst_n) && $changed(run_active)) |-> !ss_active` |
| M56 | changes_with | `hiccup_active changes only on a clock where !run_active` | 19344 | `($past(rst_n) && $changed(hiccup_active)) |-> !run_active` |
| M57 | changes_with | `g_en changes only on a clock where !en` | 8661 | not expressible: the checker has no g_en |
| M58 | changes_with | `en_from_state changes only on a clock where !run_active` | 24952 | not expressible: the checker has no en_from_state |
| M59 | changes_need_input | `g_en changes only within 0 clocks of a change of an input` | 8661 (delay 0) | not expressible: the checker has no g_en |
| M60 | min_gap | `run_active stays low at least 2 clocks between pulses` | 2982 (gaps 2982) | `($past(rst_n) && $past(rst_n, 2) && $rose(run_active)) |-> (!$past(run_active, 2))` |
| M61 | transitions | `state_out steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->3, 3->0, 3->1` | 29629 (steps 0->1 4290, 1->0 1350, 1->2 3294, 1->3 7835, 2->0 1351, 2->3 1878, 3->0 1383, 3->1 8248) | not expressible: the checker has no state_out |
| M62 | transitions | `next_state steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->1, 2->3, 3->0, 3->1` | 29447 (steps 0->1 4085, 1->0 1350, 1->2 3296, 1->3 7841, 2->0 1351, 2->1 1, 2->3 1880, 3->0 1386, 3->1 8257) | not expressible: the checker has no next_state |

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | past | `state_out == $past(next_state)` | 380179 | 1 time | E1 | not expressible: the checker has no next_state, state_out |
| N2 | transitions | `next_state never steps 2 -> 1` | 29447 | 1 time | E1 | not expressible: the checker has no next_state |
| N3 | next | `(next_state == 2'd2) |=> run_active` | 69739 | 1 time | E1 | not expressible: the checker has no next_state |
| N4 | next | `(next_state == 2'd2) |=> (state_out == 2'd2)` | 69739 | 1 time | E1 | not expressible: the checker has no next_state, state_out |
| N5 | next | `(next_state == 2'd2) |=> en_from_state` | 69739 | 1 time | E1 | not expressible: the checker has no en_from_state, next_state |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 165 (VCD time 3310000), 162 clocks into its run of counted clocks after a reset; breaks N1, N2, N3, N4, N5.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
en_SW            1   1   1   0   1   1   1   1   1   1   1   0   0   0   0   0   0
spi_enable       1   1   1   1   1   1   1   1   1   1   1   1   0   1   0   1   0
OTP              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
UVLO             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_state      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
latch_assert     0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
SS_done          0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0
window_trip_SS   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
window_trip      0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1
hiccup_done      0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   0   0
run_active       0   0   0   0   0   0   1   1   0   0   0   0   0   0   0   0   0
state_out        1   1   1   1   0   1   2   2   0   1   1   1   0   0   0   0   0
next_state       1   1   1   0   1   2   2   2   1   1   1   0   0   0   0   0   0
en_from_state    1   1   1   1   0   1   1   1   0   1   1   1   0   0   0   0   0
```
