# Trace-mined candidates for `supervisor` - 2026-12-21 - commit d71f5e4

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

Pulses no clock edge sampled - an input or the reset that moved and came back between two rising edges, which every rule here, sampled at the edges, cannot see; a break within 8 clocks after one is marked: `rst_n` to 0 in testbench at 3295000-3300100 (before clock 165).

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 5). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `en_SW` (input, 1 bit), `spi_enable` (input, 1 bit), `OTP` (input, 1 bit), `UVLO` (input, 1 bit), `latch_state` (input, 1 bit), `latch_assert` (input, 1 bit), `SS_done` (input, 1 bit), `window_trip_SS` (input, 1 bit), `window_trip` (input, 1 bit), `hiccup_done` (input, 1 bit), `en` (output, 1 bit), `ss_active` (output, 1 bit), `run_active` (output, 1 bit), `hiccup_active` (output, 1 bit), `state_out` (output, 2 bit), `g_en` (internal, 1 bit), `next_state` (internal, 2 bit), `en_from_state` (internal, 1 bit).

State registers: `state_out` (enum), `next_state` (enum).

Left out as another name of the same value: `state` = `state_out`.

| Template | Candidates | Anomalies |
|---|---:|---:|
| past | 0 | 1 |
| implies | 14 | 0 |
| next | 7 | 3 |
| holds_until | 6 | 0 |
| changes_only_when | 3 | 0 |
| changes_with | 4 | 0 |
| changes_need_input | 1 | 0 |
| min_gap | 1 | 0 |
| transitions | 2 | 1 |
| implies_and | 21 | 0 |
| next_and | 15 | 0 |
| cond_load | 2 | 0 |
| change_follows | 1 | 1 |
| cond_step | 2 | 0 |
| **total** | 79 | 6 |

Not listed: 17 a contrapositive twin; 1 a differential rule that holds on the other kind when tested directly; 3 a mutex inside a listed one-hot group; 2 a three-signal rule merged into one over a set of values; 23 a weaker cause of a listed stability rule; 83 implied through another listed implication; 13 the contrapositive of a listed implication.

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `en_from_state == ((state_out == 2'd1) || (state_out == 2'd2))` (4 combinations seen); `g_en == (en_SW && spi_enable)` (4 combinations seen).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | implies | `OTP -> (next_state == 2'd0)` | 23471 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past(OTP) |-> (state_out == 2'd0)` |
| M2 | implies | `UVLO -> (next_state == 2'd0)` | 17650 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past(UVLO) |-> (state_out == 2'd0)` |
| M3 | implies | `latch_state -> (next_state == 2'd0)` | 22324 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past(latch_state) |-> (state_out == 2'd0)` |
| M4 | implies | `latch_assert -> (next_state == 2'd0)` | 21542 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past(latch_assert) |-> (state_out == 2'd0)` |
| M5 | implies | `(state_out == 2'd0) -> !en_from_state` | 182034 (restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `(state_out == 2'd0) |-> !((state_out == 2'd1) || (state_out == 2'd2))` |
| M6 | implies | `(state_out == 2'd1) -> en_from_state` | 63083 (restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `(state_out == 2'd1) |-> ((state_out == 2'd1) || (state_out == 2'd2))` |
| M7 | implies | `(state_out == 2'd2) -> en_from_state` | 69738 (restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `(state_out == 2'd2) |-> ((state_out == 2'd1) || (state_out == 2'd2))` |
| M8 | implies | `(state_out == 2'd3) -> !en_from_state` | 65713 (restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `(state_out == 2'd3) |-> !((state_out == 2'd1) || (state_out == 2'd2))` |
| M9 | implies | `g_en -> en_SW` | 244246 (restated: g_en as (en_SW && spi_enable) (g_en defined on the value combinations the traces reached)) | `(en_SW && spi_enable) |-> en_SW` |
| M10 | implies | `g_en -> spi_enable` | 244246 (restated: g_en as (en_SW && spi_enable) (g_en defined on the value combinations the traces reached)) | `(en_SW && spi_enable) |-> spi_enable` |
| M11 | implies | `(next_state == 2'd0) -> !en` | 181830 (restated: next_state as state_out one clock later) | `$past(rst_n) && (state_out == 2'd0) |-> !$past(en)` |
| M12 | implies | `(next_state == 2'd1) -> !run_active` | 63144 (restated: next_state as state_out one clock later) | `$past(rst_n) && (state_out == 2'd1) |-> !$past(run_active)` |
| M13 | implies | `(next_state == 2'd2) -> en` | 69803 (restated: next_state as state_out one clock later) | `$past(rst_n) && (state_out == 2'd2) |-> $past(en)` |
| M14 | implies | `!g_en -> (next_state == 2'd0)` | 136322 (restated: g_en as (en_SW && spi_enable), next_state as state_out one clock later (g_en defined on the value combinations the traces reached)) | `$past(rst_n) && !$past((en_SW && spi_enable)) |-> (state_out == 2'd0)` |
| M15 | next | `!en |=> !run_active` | 250182 | `$past(rst_n) && !en |=> !run_active` |
| M16 | next | `run_active |=> !ss_active` | 69673 | `$past(rst_n) && run_active |=> !ss_active` |
| M17 | next | `(state_out == 2'd0) |=> !hiccup_active` | 181851 | `$past(rst_n) && (state_out == 2'd0) |=> !hiccup_active` |
| M18 | next | `(state_out == 2'd2) |=> !ss_active` | 69673 | `$past(rst_n) && (state_out == 2'd2) |=> !ss_active` |
| M19 | next | `(next_state == 2'd0) |=> (state_out == 2'd0)` | 181644 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd0) |=> ($past(state_out) == 2'd0)` |
| M20 | next | `(next_state == 2'd1) |=> (state_out == 2'd1)` | 63083 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd1) |=> ($past(state_out) == 2'd1)` |
| M21 | next | `(next_state == 2'd3) |=> (state_out == 2'd3)` | 65713 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd3) |=> ($past(state_out) == 2'd3)` |
| M22 | holds_until | `!en, once true, ends only on the clock after (next_state == 2'd1)` | 250448 (ends 11450; restated: next_state as state_out one clock later) | `$past(rst_n) && $past($past(rst_n)) && !$past(en) && !(state_out == 2'd1) |=> !$past(en)` |
| M23 | holds_until | `!en, once true, ends only on the clock after !en_from_state` | 250448 (ends 11450; restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `$past(rst_n) && !en && ((state_out == 2'd1) || (state_out == 2'd2)) |=> !en` |
| M24 | holds_until | `!ss_active, once true, ends only on the clock after !en_from_state` | 317485 (ends 12538; restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `$past(rst_n) && !ss_active && ((state_out == 2'd1) || (state_out == 2'd2)) |=> !ss_active` |
| M25 | holds_until | `!run_active, once true, ends only on the clock after ss_active` | 310830 (ends 3294) | `$past(rst_n) && !run_active && !ss_active |=> !run_active` |
| M26 | holds_until | `!hiccup_active, once true, ends only on the clock after en` | 314855 (ends 9713) | `$past(rst_n) && !hiccup_active && !en |=> !hiccup_active` |
| M27 | holds_until | `!en_from_state, once true, ends only on the clock after (next_state == 2'd1)` | 247747 (ends 12538; restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)), next_state as state_out one clock later (en_from_state defined on the value combinations the traces reached)) | `$past(rst_n) && $past($past(rst_n)) && !$past(((state_out == 2'd1) || (state_out == 2'd2))) && !(state_out == 2'd1) |=> !$past(((state_out == 2'd1) || (state_out == 2'd2)))` |
| M28 | changes_only_when | `en changes only on the clock after g_en` | 22777 (restated: g_en as (en_SW && spi_enable) (g_en defined on the value combinations the traces reached)) | `$past(rst_n) && !(en_SW && spi_enable) |=> $stable(en)` |
| M29 | changes_only_when | `ss_active changes only on the clock after !run_active` | 25017 | `$past(rst_n) && run_active |=> $stable(ss_active)` |
| M30 | changes_only_when | `run_active changes only on the clock after en_from_state` | 6523 (restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `$past(rst_n) && !((state_out == 2'd1) || (state_out == 2'd2)) |=> $stable(run_active)` |
| M31 | changes_with | `run_active changes only on a clock where !ss_active` | 6523 | `($past(rst_n) && $changed(run_active)) |-> !ss_active` |
| M32 | changes_with | `hiccup_active changes only on a clock where !run_active` | 19344 | `($past(rst_n) && $changed(hiccup_active)) |-> !run_active` |
| M33 | changes_with | `g_en changes only on a clock where !en` | 8661 (restated: g_en as (en_SW && spi_enable) (g_en defined on the value combinations the traces reached)) | `($past(rst_n) && $changed((en_SW && spi_enable))) |-> !en` |
| M34 | changes_with | `en_from_state changes only on a clock where !run_active` | 24952 (restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `($past(rst_n) && $changed(((state_out == 2'd1) || (state_out == 2'd2)))) |-> !run_active` |
| M35 | changes_need_input | `g_en changes only within 0 clocks of a change of an input` | 8661 (delay 0; restated: g_en as (en_SW && spi_enable) (g_en defined on the value combinations the traces reached)) | `($past(rst_n) && $changed((en_SW && spi_enable))) |-> ($changed(en_SW) || $changed(spi_enable) || $changed(OTP) || $changed(UVLO) || $changed(latch_state) || $changed(latch_assert) || $changed(SS_done) || $changed(window_trip_SS) || $changed(window_trip) || $changed(hiccup_done))` |
| M36 | min_gap | `run_active stays low at least 2 clocks between pulses` | 2982 (gaps 2982) | `($past(rst_n) && $past(rst_n, 2) && $rose(run_active)) |-> (!$past(run_active, 2))` |
| M37 | transitions | `state_out steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->3, 3->0, 3->1` | 29629 (steps 0->1 4290, 1->0 1350, 1->2 3294, 1->3 7835, 2->0 1351, 2->3 1878, 3->0 1383, 3->1 8248) | `($past(rst_n) && $changed(state_out)) |-> ((($past(state_out) == pmic_types_pkg::S_OFF) && (state_out == pmic_types_pkg::S_SS)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_RUN)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_HICCUP)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_HICCUP)) || (($past(state_out) == pmic_types_pkg::S_HICCUP) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_HICCUP) && (state_out == pmic_types_pkg::S_SS)))` |
| M38 | transitions | `next_state steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->1, 2->3, 3->0, 3->1` | 29447 (steps 0->1 4085, 1->0 1350, 1->2 3296, 1->3 7841, 2->0 1351, 2->1 1, 2->3 1880, 3->0 1386, 3->1 8257; restated: next_state as state_out one clock later) | `$past(rst_n) && ($past($past(rst_n)) && $changed(state_out)) |-> ((($past(state_out) == pmic_types_pkg::S_OFF) && (state_out == pmic_types_pkg::S_SS)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_RUN)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_HICCUP)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_SS)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_HICCUP)) || (($past(state_out) == pmic_types_pkg::S_HICCUP) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_HICCUP) && (state_out == pmic_types_pkg::S_SS)))` |
| M39 | implies_and | `(window_trip_SS && (next_state == 2'd1)) -> !en` | 6696 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(window_trip_SS) && (state_out == 2'd1)) |-> !$past(en)` |
| M40 | implies_and | `(!hiccup_done && (next_state == 2'd1)) -> !hiccup_active` | 31822 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(hiccup_done) && (state_out == 2'd1)) |-> !$past(hiccup_active)` |
| M41 | implies_and | `(!en && (next_state == 2'd3)) -> !run_active` | 56070 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(en) && (state_out == 2'd3)) |-> !$past(run_active)` |
| M42 | implies_and | `(!en && (next_state inside {2'd1, 2'd3})) -> !ss_active` | 68618 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(en) && (state_out inside {2'd1, 2'd3})) |-> !$past(ss_active)` |
| M43 | implies_and | `(hiccup_done && (next_state == 2'd3)) -> en` | 7866 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(hiccup_done) && (state_out == 2'd3)) |-> $past(en)` |
| M44 | implies_and | `(!en && (next_state == 2'd3)) -> hiccup_active` | 56070 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(en) && (state_out == 2'd3)) |-> $past(hiccup_active)` |
| M45 | implies_and | `(!ss_active && (next_state == 2'd2)) -> run_active` | 66507 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(ss_active) && (state_out == 2'd2)) |-> $past(run_active)` |
| M46 | implies_and | `(en && (next_state == 2'd1)) -> ss_active` | 50596 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(en) && (state_out == 2'd1)) |-> $past(ss_active)` |
| M47 | implies_and | `(!en && run_active) -> (next_state == 2'd0)` | 1351 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(en) && $past(run_active)) |-> (state_out == 2'd0)` |
| M48 | implies_and | `(SS_done && (next_state == 2'd1)) -> !en` | 3867 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(SS_done) && (state_out == 2'd1)) |-> !$past(en)` |
| M49 | implies_and | `(hiccup_done && (next_state == 2'd3)) -> !hiccup_active` | 7866 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(hiccup_done) && (state_out == 2'd3)) |-> !$past(hiccup_active)` |
| M50 | implies_and | `(!window_trip && (next_state == 2'd3)) -> !run_active` | 39372 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(window_trip) && (state_out == 2'd3)) |-> !$past(run_active)` |
| M51 | implies_and | `(!window_trip_SS && (next_state == 2'd3)) -> !ss_active` | 35313 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(window_trip_SS) && (state_out == 2'd3)) |-> !$past(ss_active)` |
| M52 | implies_and | `(!SS_done && (next_state == 2'd2)) -> run_active` | 34019 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(SS_done) && (state_out == 2'd2)) |-> $past(run_active)` |
| M53 | implies_and | `(window_trip && (next_state == 2'd2)) -> ss_active` | 1577 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(window_trip) && (state_out == 2'd2)) |-> $past(ss_active)` |
| M54 | implies_and | `(!en && ss_active) -> (next_state == 2'd0)` | 1350 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(en) && $past(ss_active)) |-> (state_out == 2'd0)` |
| M55 | implies_and | `(window_trip && (next_state == 2'd2)) -> !run_active` | 1577 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(window_trip) && (state_out == 2'd2)) |-> !$past(run_active)` |
| M56 | implies_and | `(!SS_done && (next_state == 2'd2)) -> !ss_active` | 34019 (restated: next_state as state_out one clock later) | `$past(rst_n) && (!$past(SS_done) && (state_out == 2'd2)) |-> !$past(ss_active)` |
| M57 | implies_and | `(window_trip_SS && (next_state == 2'd2)) -> run_active` | 11457 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(window_trip_SS) && (state_out == 2'd2)) |-> $past(run_active)` |
| M58 | implies_and | `(window_trip_SS && (next_state inside {2'd1, 2'd2})) -> !ss_active` | 18153 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(window_trip_SS) && (state_out inside {2'd1, 2'd2})) |-> !$past(ss_active)` |
| M59 | implies_and | `(SS_done && (next_state == 2'd1)) -> !ss_active` | 3867 (restated: next_state as state_out one clock later) | `$past(rst_n) && ($past(SS_done) && (state_out == 2'd1)) |-> !$past(ss_active)` |
| M60 | next_and | `(window_trip_SS && ss_active) |=> !en` | 8374 | `$past(rst_n) && (window_trip_SS && ss_active) |=> !en` |
| M61 | next_and | `(hiccup_done && !en) |=> !hiccup_active` | 69522 | `$past(rst_n) && (hiccup_done && !en) |=> !hiccup_active` |
| M62 | next_and | `(window_trip && !ss_active) |=> !run_active` | 72637 | `$past(rst_n) && (window_trip && !ss_active) |=> !run_active` |
| M63 | next_and | `(SS_done && en) |=> !ss_active` | 39471 | `$past(rst_n) && (SS_done && en) |=> !ss_active` |
| M64 | next_and | `(!en && run_active) |=> (state_out == 2'd0)` | 1350 | `$past(rst_n) && (!en && run_active) |=> (state_out == 2'd0)` |
| M65 | next_and | `(window_trip && run_active) |=> !en` | 2388 | `$past(rst_n) && (window_trip && run_active) |=> !en` |
| M66 | next_and | `(hiccup_done && hiccup_active) |=> !hiccup_active` | 8793 | `$past(rst_n) && (hiccup_done && hiccup_active) |=> !hiccup_active` |
| M67 | next_and | `(!SS_done && window_trip) |=> !run_active` | 62439 | `$past(rst_n) && (!SS_done && window_trip) |=> !run_active` |
| M68 | next_and | `(window_trip_SS && en) |=> !ss_active` | 19352 | `$past(rst_n) && (window_trip_SS && en) |=> !ss_active` |
| M69 | next_and | `(!en && ss_active) |=> (state_out == 2'd0)` | 1350 | `$past(rst_n) && (!en && ss_active) |=> (state_out == 2'd0)` |
| M70 | next_and | `(window_trip_SS && window_trip) |=> !run_active` | 23665 | `$past(rst_n) && (window_trip_SS && window_trip) |=> !run_active` |
| M71 | next_and | `(window_trip_SS && ss_active) |=> !ss_active` | 8374 | `$past(rst_n) && (window_trip_SS && ss_active) |=> !ss_active` |
| M72 | next_and | `(window_trip && run_active) |=> !run_active` | 2388 | `$past(rst_n) && (window_trip && run_active) |=> !run_active` |
| M73 | next_and | `(SS_done && ss_active) |=> !ss_active` | 5868 | `$past(rst_n) && (SS_done && ss_active) |=> !ss_active` |
| M74 | next_and | `(!en && ss_active) |=> !ss_active` | 1350 | `$past(rst_n) && (!en && ss_active) |=> !ss_active` |
| M75 | cond_load | `!run_active |=> state_out == $past(next_state)` | 310506 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past($past(rst_n)) && !$past(run_active) |=> ($past(state_out) == $past(state_out))` |
| M76 | cond_load | `!en |=> state_out == $past(next_state)` | 250182 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past($past(rst_n)) && !$past(en) |=> ($past(state_out) == $past(state_out))` |
| M77 | change_follows | `en_from_state changes only 0 clocks after a change of state_out` | 24952 (delay 0; restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)) (en_from_state defined on the value combinations the traces reached)) | `($past(rst_n) && $changed(((state_out == 2'd1) || (state_out == 2'd2)))) |-> $changed(state_out)` |
| M78 | cond_step | `(!run_active && (next_state == 2'd2)) |=> state_out == $past(state_out) + 1` | 3294 (restated: next_state as state_out one clock later) | `$past(rst_n) && $past($past(rst_n)) && (!$past(run_active) && (state_out == 2'd2)) |=> (($past(state_out) == $past($past(state_out)) + 1'b1))` |
| M79 | cond_step | `!g_en |=> next_state == $past(next_state) + 1 or 0` | 136188 (restated: g_en as (en_SW && spi_enable), next_state as state_out one clock later (g_en defined on the value combinations the traces reached)) | `$past(rst_n) && $past($past(rst_n)) && !$past((en_SW && spi_enable)) |=> ((state_out == $past(state_out) + 1'b1) || (state_out == '0))` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion.

<details><summary>37 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | onehot_group | `$onehot0({hiccup_active, run_active, ss_active})` | 380568 | `$onehot0({hiccup_active, run_active, ss_active})` | a_hiccup_active_decode, a_run_active_decode, a_ss_active_decode | implied |
| L2 | implies | `en -> g_en` | 130120 | `en |-> (en_SW && spi_enable)` | a_hard_fault_holds_en_low | implied |
| L3 | implies | `en -> en_from_state` | 130120 | `en |-> ((state_out == 2'd1) || (state_out == 2'd2))` | a_en_only_in_ss_or_run | implied |
| L4 | implies | `ss_active -> (state_out == 2'd1)` | 63083 | `ss_active |-> (state_out == 2'd1)` | a_ss_active_decode | implied |
| L5 | implies | `ss_active -> en_from_state` | 63083 | `ss_active |-> ((state_out == 2'd1) || (state_out == 2'd2))` | a_ss_active_decode | implied |
| L6 | implies | `run_active -> (state_out == 2'd2)` | 69738 | `run_active |-> (state_out == 2'd2)` | a_run_active_decode | implied |
| L7 | implies | `run_active -> en_from_state` | 69738 | `run_active |-> ((state_out == 2'd1) || (state_out == 2'd2))` | a_run_active_decode | implied |
| L8 | implies | `hiccup_active -> (state_out == 2'd3)` | 65713 | `hiccup_active |-> (state_out == 2'd3)` | a_hiccup_active_decode | implied |
| L9 | implies | `(state_out == 2'd1) -> ss_active` | 63083 | `(state_out == 2'd1) |-> ss_active` | a_ss_active_decode | implied |
| L10 | implies | `(state_out == 2'd2) -> run_active` | 69738 | `(state_out == 2'd2) |-> run_active` | a_run_active_decode | implied |
| L11 | implies | `(state_out == 2'd3) -> hiccup_active` | 65713 | `(state_out == 2'd3) |-> hiccup_active` | a_hiccup_active_decode | implied |
| L12 | mutex | `never OTP and en together` | 23471 | `!(OTP && en)` | a_hard_fault_holds_en_low | implied |
| L13 | mutex | `never UVLO and en together` | 17650 | `!(UVLO && en)` | a_hard_fault_holds_en_low | implied |
| L14 | mutex | `never en and latch_state together` | 22324 | `!(en && latch_state)` | a_hard_fault_holds_en_low | implied |
| L15 | mutex | `never en and latch_assert together` | 21542 | `!(en && latch_assert)` | a_hard_fault_holds_en_low | implied |
| L16 | mutex | `never en and hiccup_active together` | 65713 | `!(en && hiccup_active)` | a_en_only_in_ss_or_run, a_hiccup_active_decode | implied |
| L17 | mutex | `never en_from_state and hiccup_active together` | 65713 | `!(((state_out == 2'd1) || (state_out == 2'd2)) && hiccup_active)` | a_hiccup_active_decode | implied |
| L18 | next | `(next_state == 2'd1) |=> ss_active` | 63083 | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd1) |=> $past(ss_active)` | a_ss_active_decode | implied |
| L19 | next | `(next_state == 2'd2) |=> !ss_active` | 69739 | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> !$past(ss_active)` | a_ss_active_decode | implied |
| L20 | next | `(next_state == 2'd2) |=> !hiccup_active` | 69739 | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> !$past(hiccup_active)` | a_hiccup_active_decode | implied |
| L21 | next | `(next_state == 2'd3) |=> hiccup_active` | 65713 | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd3) |=> $past(hiccup_active)` | a_hiccup_active_decode | implied |
| L22 | holds_until | `!ss_active, once true, ends only on the clock after (next_state == 2'd1)` | 317485 | `$past(rst_n) && $past($past(rst_n)) && !$past(ss_active) && !(state_out == 2'd1) |=> !$past(ss_active)` | a_ss_active_decode | implied |
| L23 | holds_until | `!run_active, once true, ends only on the clock after (next_state == 2'd2)` | 310830 | `$past(rst_n) && $past($past(rst_n)) && !$past(run_active) && !(state_out == 2'd2) |=> !$past(run_active)` | a_run_active_decode | implied |
| L24 | holds_until | `!hiccup_active, once true, ends only on the clock after (next_state == 2'd3)` | 314855 | `$past(rst_n) && $past($past(rst_n)) && !$past(hiccup_active) && !(state_out == 2'd3) |=> !$past(hiccup_active)` | a_hiccup_active_decode | implied |
| L25 | implies_and | `(en && !ss_active) -> run_active` | 68387 | `(en && !ss_active) |-> run_active` | a_en_only_in_ss_or_run, a_run_active_decode, a_ss_active_decode | implied |
| L26 | next_and | `(SS_done && (next_state == 2'd2)) |=> run_active` | 35746 | `$past(rst_n) && $past($past(rst_n)) && ($past(SS_done) && (state_out == 2'd2)) |=> $past(run_active)` | a_run_active_decode | implied |
| L27 | next_and | `(hiccup_done && (next_state == 2'd2)) |=> run_active` | 25129 | `$past(rst_n) && $past($past(rst_n)) && ($past(hiccup_done) && (state_out == 2'd2)) |=> $past(run_active)` | a_run_active_decode | implied |
| L28 | next_and | `(window_trip_SS && (next_state == 2'd2)) |=> run_active` | 11443 | `$past(rst_n) && $past($past(rst_n)) && ($past(window_trip_SS) && (state_out == 2'd2)) |=> $past(run_active)` | a_run_active_decode | implied |
| L29 | next_and | `(!run_active && (next_state == 2'd2)) |=> run_active` | 3294 | `$past(rst_n) && $past($past(rst_n)) && (!$past(run_active) && (state_out == 2'd2)) |=> $past(run_active)` | a_run_active_decode | implied |
| L30 | next_and | `(ss_active && (next_state == 2'd2)) |=> run_active` | 3294 | `$past(rst_n) && $past($past(rst_n)) && ($past(ss_active) && (state_out == 2'd2)) |=> $past(run_active)` | a_run_active_decode | implied |
| L31 | next_and | `(window_trip && (next_state == 2'd2)) |=> run_active` | 1576 | `$past(rst_n) && $past($past(rst_n)) && ($past(window_trip) && (state_out == 2'd2)) |=> $past(run_active)` | a_run_active_decode | implied |
| L32 | change_follows | `ss_active changes only 0 clocks after a change of state_out` | 25017 | `($past(rst_n) && $changed(ss_active)) |-> $changed(state_out)` | a_ss_active_decode | implied |
| L33 | change_follows | `ss_active changes only 1 clock after a change of next_state` | 25017 | `$past(rst_n) && ($past($past(rst_n)) && $past($past(rst_n), 2) && $changed($past(ss_active))) |-> ($past(state_out, 1) != $past(state_out, 2))` | a_ss_active_decode | implied |
| L34 | change_follows | `run_active changes only 0 clocks after a change of state_out` | 6523 | `($past(rst_n) && $changed(run_active)) |-> $changed(state_out)` | a_run_active_decode | implied |
| L35 | change_follows | `hiccup_active changes only 0 clocks after a change of state_out` | 19344 | `($past(rst_n) && $changed(hiccup_active)) |-> $changed(state_out)` | a_hiccup_active_decode | implied |
| L36 | change_follows | `hiccup_active changes only 1 clock after a change of next_state` | 19344 | `$past(rst_n) && ($past($past(rst_n)) && $past($past(rst_n), 2) && $changed($past(hiccup_active))) |-> ($past(state_out, 1) != $past(state_out, 2))` | a_hiccup_active_decode | implied |
| L37 | cond_step | `(run_active && (next_state == 2'd3)) |=> state_out == $past(state_out) + 1` | 1878 | `$past(rst_n) && $past($past(rst_n)) && ($past(run_active) && (state_out == 2'd3)) |=> (($past(state_out) == $past($past(state_out)) + 1'b1))` | a_run_active_decode | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `next_state` | internal | 2 | N2 | - | no definition over the checker's ports was found |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- input combinations never reached: `OTP == 1 while next_state == 1`; `OTP == 1 while next_state == 2`; `OTP == 1 while next_state == 3`; `UVLO == 1 while next_state == 1`; `UVLO == 1 while next_state == 2`; `UVLO == 1 while next_state == 3`; `en_SW == 0 while next_state == 1`; `en_SW == 0 while next_state == 2`; `en_SW == 0 while next_state == 3`; `latch_assert == 1 while next_state == 1`; `latch_assert == 1 while next_state == 2`; `latch_assert == 1 while next_state == 3`; `latch_state == 1 while next_state == 1`; `latch_state == 1 while next_state == 2`; `latch_state == 1 while next_state == 3`; `spi_enable == 0 while next_state == 1`; `spi_enable == 0 while next_state == 2`; `spi_enable == 0 while next_state == 3`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `next_state changes only on the clock after !OTP` (29447; broken at shadow clock 10479); changes_only_when `next_state changes only on the clock after !UVLO` (29447; broken at shadow clock 1675); changes_only_when `g_en changes only on the clock after spi_enable` (8661; broken at shadow clock 1988); pulse_width `ss_active is high at most 8 clocks at a time` (3127; broken at shadow clock 490); next `OTP |=> (next_state == 2'd0)` (2058; broken at shadow clock 10479); next `!spi_enable |=> !g_en` (2054; broken at shadow clock 1988); next `UVLO |=> (next_state == 2'd0)` (2054; broken at shadow clock 1675); next `latch_assert |=> (next_state == 2'd0)` (2054; broken at shadow clock 4879); next `latch_state |=> (next_state == 2'd0)` (2054; broken at shadow clock 3692); pulse_width `hiccup_active is high at most 5 clocks at a time` (1050; broken at shadow clock 565); min_gap `hiccup_active stays low at least 2 clocks between pulses` (1049; broken at shadow clock 954); pulse_width `run_active is high at most 8 clocks at a time` (1039; broken at shadow clock 520)

- holds only on the shadow traces: past `state_out == $past(next_state)` (366701; broken at testbench clock 165); next `(next_state == 2'd2) |=> (state_out == 2'd2)` (68681; broken at testbench clock 165); next `(next_state == 2'd2) |=> run_active` (68681; broken at testbench clock 165); transitions `next_state steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->3, 3->0, 3->1` (21114; not tested: unknown name S_OFF)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | change_follows | `state_out changes only 1 clock after a change of next_state` | 29629 (delay 1; restated: next_state as state_out one clock later) | 1 time, only after an unsampled pulse | E1 | `$past(rst_n) && ($past($past(rst_n)) && $past($past(rst_n), 2) && $changed($past(state_out))) |-> ($past(state_out, 1) != $past(state_out, 2))` |
| N2 | past | `state_out == $past(next_state)` | 380179 | 1 time, only after an unsampled pulse | E1 | not expressible: the checker has no next_state |
| N3 | transitions | `next_state never steps 2 -> 1` | 29447 (restated: next_state as state_out one clock later) | 1 time, only after an unsampled pulse | E1 | `$past(rst_n) && ($past($past(rst_n)) && ($past(state_out) == pmic_types_pkg::S_RUN)) |-> (state_out != pmic_types_pkg::S_SS)` |
| N4 | next | `(next_state == 2'd2) |=> run_active` | 69739 (restated: next_state as state_out one clock later) | 1 time, only after an unsampled pulse | E1 | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> $past(run_active)` |
| N5 | next | `(next_state == 2'd2) |=> (state_out == 2'd2)` | 69739 (restated: next_state as state_out one clock later) | 1 time, only after an unsampled pulse | E1 | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> ($past(state_out) == 2'd2)` |
| N6 | next | `(next_state == 2'd2) |=> en_from_state` | 69739 (restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)), next_state as state_out one clock later (en_from_state defined on the value combinations the traces reached)) | 1 time, only after an unsampled pulse | E1 | `$past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> $past(((state_out == 2'd1) || (state_out == 2'd2)))` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 165 (VCD time 3310000), 162 clocks into its run of counted clocks after a reset, after an unsampled pulse on rst_n at VCD time 3295000; breaks N1, N2, N3, N4, N5, N6.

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
