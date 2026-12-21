# Trace-mined candidates for `supervisor` - 2026-12-21 - commit c1b18e8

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
| next | 0 | 3 |
| transitions | 0 | 1 |
| change_follows | 0 | 1 |
| **total** | 0 | 6 |

Not listed: 17 a contrapositive twin; 1 a differential rule that holds on the other kind when tested directly; 3 a mutex inside a listed one-hot group; 2 a three-signal rule merged into one over a set of values; 23 a weaker cause of a listed stability rule; 83 implied through another listed implication; 13 the contrapositive of a listed implication.

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `en_from_state == ((state_out == 2'd1) || (state_out == 2'd2))` (4 combinations seen); `g_en == (en_SW && spi_enable)` (4 combinations seen).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>116 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | onehot_group | `$onehot0({hiccup_active, run_active, ss_active})` | 380568 | `$onehot0({hiccup_active, run_active, ss_active})` | a_hiccup_active_decode, a_run_active_decode, a_ss_active_decode | implied |
| L2 | implies | `OTP -> (next_state == 2'd0)` | 23471 | `out_of_reset && $past(rst_n) && $past(OTP) |-> (state_out == 2'd0)` | a_hard_fault_to_off, a_off_holds_on_fault | implied |
| L3 | implies | `UVLO -> (next_state == 2'd0)` | 17650 | `out_of_reset && $past(rst_n) && $past(UVLO) |-> (state_out == 2'd0)` | a_hard_fault_to_off, a_off_holds_on_fault | implied |
| L4 | implies | `latch_state -> (next_state == 2'd0)` | 22324 | `out_of_reset && $past(rst_n) && $past(latch_state) |-> (state_out == 2'd0)` | a_hard_fault_to_off, a_off_holds_on_fault | implied |
| L5 | implies | `latch_assert -> (next_state == 2'd0)` | 21542 | `out_of_reset && $past(rst_n) && $past(latch_assert) |-> (state_out == 2'd0)` | a_hard_fault_to_off, a_off_holds_on_fault | implied |
| L6 | implies | `en -> g_en` | 130120 | `en |-> (en_SW && spi_enable)` | a_hard_fault_holds_en_low | implied |
| L7 | implies | `en -> en_from_state` | 130120 | `en |-> ((state_out == 2'd1) || (state_out == 2'd2))` | a_en_only_in_ss_or_run | implied |
| L8 | implies | `ss_active -> (state_out == 2'd1)` | 63083 | `ss_active |-> (state_out == 2'd1)` | a_ss_active_decode | implied |
| L9 | implies | `ss_active -> en_from_state` | 63083 | `ss_active |-> ((state_out == 2'd1) || (state_out == 2'd2))` | a_ss_active_decode | implied |
| L10 | implies | `run_active -> (state_out == 2'd2)` | 69738 | `run_active |-> (state_out == 2'd2)` | a_run_active_decode | implied |
| L11 | implies | `run_active -> en_from_state` | 69738 | `run_active |-> ((state_out == 2'd1) || (state_out == 2'd2))` | a_run_active_decode | implied |
| L12 | implies | `hiccup_active -> (state_out == 2'd3)` | 65713 | `hiccup_active |-> (state_out == 2'd3)` | a_hiccup_active_decode | implied |
| L13 | implies | `(state_out == 2'd0) -> !en_from_state` | 182034 | `(state_out == 2'd0) |-> !((state_out == 2'd1) || (state_out == 2'd2))` | no assertion | true by construction |
| L14 | implies | `(state_out == 2'd1) -> ss_active` | 63083 | `(state_out == 2'd1) |-> ss_active` | a_ss_active_decode | implied |
| L15 | implies | `(state_out == 2'd1) -> en_from_state` | 63083 | `(state_out == 2'd1) |-> ((state_out == 2'd1) || (state_out == 2'd2))` | no assertion | true by construction |
| L16 | implies | `(state_out == 2'd2) -> run_active` | 69738 | `(state_out == 2'd2) |-> run_active` | a_run_active_decode | implied |
| L17 | implies | `(state_out == 2'd2) -> en_from_state` | 69738 | `(state_out == 2'd2) |-> ((state_out == 2'd1) || (state_out == 2'd2))` | no assertion | true by construction |
| L18 | implies | `(state_out == 2'd3) -> hiccup_active` | 65713 | `(state_out == 2'd3) |-> hiccup_active` | a_hiccup_active_decode | implied |
| L19 | implies | `(state_out == 2'd3) -> !en_from_state` | 65713 | `(state_out == 2'd3) |-> !((state_out == 2'd1) || (state_out == 2'd2))` | no assertion | true by construction |
| L20 | implies | `g_en -> en_SW` | 244246 | `(en_SW && spi_enable) |-> en_SW` | no assertion | true by construction |
| L21 | implies | `g_en -> spi_enable` | 244246 | `(en_SW && spi_enable) |-> spi_enable` | no assertion | true by construction |
| L22 | implies | `(next_state == 2'd0) -> !en` | 181830 | `out_of_reset && $past(rst_n) && (state_out == 2'd0) |-> !$past(en)` | a_en_high_when_allowed, a_en_only_in_ss_or_run, a_hard_fault_holds_en_low, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_reset_means_off, a_reset_pulse_lands_off, a_hiccup_holds, a_hiccup_to_ss, a_run_holds, a_run_to_hiccup, a_ss_to_hiccup, a_hiccup_active_decode, a_run_active_decode, a_ss_active_decode, a_ss_holds, a_ss_to_run | implied |
| L23 | implies | `(next_state == 2'd1) -> !run_active` | 63144 | `out_of_reset && $past(rst_n) && (state_out == 2'd1) |-> !$past(run_active)` | a_hard_fault_to_off, a_run_active_decode, a_run_holds, a_run_to_hiccup | implied |
| L24 | implies | `(next_state == 2'd2) -> en` | 69803 | `out_of_reset && $past(rst_n) && (state_out == 2'd2) |-> $past(en)` | a_en_high_when_allowed, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_holds, a_hiccup_to_ss | implied |
| L25 | implies | `!g_en -> (next_state == 2'd0)` | 136322 | `out_of_reset && $past(rst_n) && !$past((en_SW && spi_enable)) |-> (state_out == 2'd0)` | a_hard_fault_to_off, a_off_holds_on_fault | implied |
| L26 | mutex | `never OTP and en together` | 23471 | `!(OTP && en)` | a_hard_fault_holds_en_low | implied |
| L27 | mutex | `never UVLO and en together` | 17650 | `!(UVLO && en)` | a_hard_fault_holds_en_low | implied |
| L28 | mutex | `never en and latch_state together` | 22324 | `!(en && latch_state)` | a_hard_fault_holds_en_low | implied |
| L29 | mutex | `never en and latch_assert together` | 21542 | `!(en && latch_assert)` | a_hard_fault_holds_en_low | implied |
| L30 | mutex | `never en and hiccup_active together` | 65713 | `!(en && hiccup_active)` | a_en_only_in_ss_or_run, a_hiccup_active_decode | implied |
| L31 | mutex | `never en_from_state and hiccup_active together` | 65713 | `!(((state_out == 2'd1) || (state_out == 2'd2)) && hiccup_active)` | a_hiccup_active_decode | implied |
| L32 | next | `!en |=> !run_active` | 250182 | `$past(rst_n) && !en |=> !run_active` | a_en_high_when_allowed, a_run_active_decode, a_hard_fault_to_off, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off | implied |
| L33 | next | `run_active |=> !ss_active` | 69673 | `$past(rst_n) && run_active |=> !ss_active` | a_run_active_decode, a_ss_active_decode, a_hard_fault_to_off, a_reset_pulse_lands_off, a_run_holds, a_run_to_hiccup | implied |
| L34 | next | `(state_out == 2'd0) |=> !hiccup_active` | 181851 | `$past(rst_n) && (state_out == 2'd0) |=> !hiccup_active` | a_hiccup_active_decode, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off | implied |
| L35 | next | `(state_out == 2'd2) |=> !ss_active` | 69673 | `$past(rst_n) && (state_out == 2'd2) |=> !ss_active` | a_hard_fault_to_off, a_reset_pulse_lands_off, a_ss_active_decode, a_run_holds, a_run_to_hiccup | implied |
| L36 | next | `(next_state == 2'd0) |=> (state_out == 2'd0)` | 181644 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd0) |=> (!(out_of_reset) || (($past(state_out) == 2'd0)))` | no assertion | true by construction |
| L37 | next | `(next_state == 2'd1) |=> ss_active` | 63083 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd1) |=> (!(out_of_reset) || ($past(ss_active)))` | a_ss_active_decode | implied |
| L38 | next | `(next_state == 2'd1) |=> (state_out == 2'd1)` | 63083 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd1) |=> (!(out_of_reset) || (($past(state_out) == 2'd1)))` | no assertion | true by construction |
| L39 | next | `(next_state == 2'd2) |=> !ss_active` | 69739 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> (!(out_of_reset) || (!$past(ss_active)))` | a_ss_active_decode | implied |
| L40 | next | `(next_state == 2'd2) |=> !hiccup_active` | 69739 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> (!(out_of_reset) || (!$past(hiccup_active)))` | a_hiccup_active_decode | implied |
| L41 | next | `(next_state == 2'd3) |=> hiccup_active` | 65713 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd3) |=> (!(out_of_reset) || ($past(hiccup_active)))` | a_hiccup_active_decode | implied |
| L42 | next | `(next_state == 2'd3) |=> (state_out == 2'd3)` | 65713 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd3) |=> (!(out_of_reset) || (($past(state_out) == 2'd3)))` | no assertion | true by construction |
| L43 | holds_until | `!en, once true, ends only on the clock after (next_state == 2'd1)` | 250448 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && !$past(en) && !(state_out == 2'd1) |=> (!(out_of_reset) || (!$past(en)))` | a_en_high_when_allowed, a_en_only_in_ss_or_run, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_holds, a_hiccup_to_ss | implied |
| L44 | holds_until | `!en, once true, ends only on the clock after !en_from_state` | 250448 | `$past(rst_n) && !en && ((state_out == 2'd1) || (state_out == 2'd2)) |=> !en` | a_en_high_when_allowed, a_en_only_in_ss_or_run, a_hard_fault_to_off, a_reset_pulse_lands_off | implied |
| L45 | holds_until | `!ss_active, once true, ends only on the clock after (next_state == 2'd1)` | 317485 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && !$past(ss_active) && !(state_out == 2'd1) |=> (!(out_of_reset) || (!$past(ss_active)))` | a_ss_active_decode | implied |
| L46 | holds_until | `!ss_active, once true, ends only on the clock after !en_from_state` | 317485 | `$past(rst_n) && !ss_active && ((state_out == 2'd1) || (state_out == 2'd2)) |=> !ss_active` | a_hard_fault_to_off, a_reset_pulse_lands_off, a_ss_active_decode, a_run_holds, a_run_to_hiccup | implied |
| L47 | holds_until | `!run_active, once true, ends only on the clock after ss_active` | 310830 | `$past(rst_n) && !run_active && !ss_active |=> !run_active` | a_run_active_decode, a_ss_active_decode, a_hard_fault_to_off, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off | implied |
| L48 | holds_until | `!run_active, once true, ends only on the clock after (next_state == 2'd2)` | 310830 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && !$past(run_active) && !(state_out == 2'd2) |=> (!(out_of_reset) || (!$past(run_active)))` | a_run_active_decode | implied |
| L49 | holds_until | `!hiccup_active, once true, ends only on the clock after (next_state == 2'd3)` | 314855 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && !$past(hiccup_active) && !(state_out == 2'd3) |=> (!(out_of_reset) || (!$past(hiccup_active)))` | a_hiccup_active_decode | implied |
| L50 | holds_until | `!hiccup_active, once true, ends only on the clock after en` | 314855 | `$past(rst_n) && !hiccup_active && !en |=> !hiccup_active` | a_en_high_when_allowed, a_hiccup_active_decode, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off | implied |
| L51 | holds_until | `!en_from_state, once true, ends only on the clock after (next_state == 2'd1)` | 247747 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && !$past(((state_out == 2'd1) || (state_out == 2'd2))) && !(state_out == 2'd1) |=> (!(out_of_reset) || (!$past(((state_out == 2'd1) || (state_out == 2'd2)))))` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_holds, a_hiccup_to_ss | implied |
| L52 | changes_only_when | `en changes only on the clock after g_en` | 22777 | `$past(rst_n) && !(en_SW && spi_enable) |=> $stable(en)` | a_hard_fault_holds_en_low, a_en_only_in_ss_or_run, a_hard_fault_to_off, a_off_holds_on_fault, a_reset_pulse_lands_off | implied |
| L53 | changes_only_when | `ss_active changes only on the clock after !run_active` | 25017 | `$past(rst_n) && run_active |=> $stable(ss_active)` | a_run_active_decode, a_ss_active_decode, a_hard_fault_to_off, a_reset_pulse_lands_off, a_run_holds, a_run_to_hiccup | implied |
| L54 | changes_only_when | `run_active changes only on the clock after en_from_state` | 6523 | `$past(rst_n) && !((state_out == 2'd1) || (state_out == 2'd2)) |=> $stable(run_active)` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off, a_run_active_decode, a_hiccup_holds, a_hiccup_to_ss | implied |
| L55 | changes_with | `run_active changes only on a clock where !ss_active` | 6523 | `($past(rst_n) && $changed(run_active)) |-> !ss_active` | a_run_active_decode, a_ss_active_decode, a_hard_fault_to_off, a_reset_pulse_lands_off, a_run_holds, a_run_to_hiccup | implied |
| L56 | changes_with | `hiccup_active changes only on a clock where !run_active` | 19344 | `($past(rst_n) && $changed(hiccup_active)) |-> !run_active` | a_hiccup_active_decode, a_run_active_decode, a_hard_fault_to_off, a_hiccup_holds, a_hiccup_to_ss, a_reset_pulse_lands_off | implied |
| L57 | changes_with | `g_en changes only on a clock where !en` | 8661 | `($past(rst_n) && $changed((en_SW && spi_enable))) |-> !en` | a_hard_fault_holds_en_low, a_en_only_in_ss_or_run, a_hard_fault_to_off, a_off_holds_on_fault, a_reset_pulse_lands_off | implied |
| L58 | changes_with | `en_from_state changes only on a clock where !run_active` | 24952 | `($past(rst_n) && $changed(((state_out == 2'd1) || (state_out == 2'd2)))) |-> !run_active` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off, a_run_active_decode, a_hiccup_holds, a_hiccup_to_ss | implied |
| L59 | changes_need_input | `g_en changes only within 0 clocks of a change of an input` | 8661 | `($past(rst_n) && $changed((en_SW && spi_enable))) |-> ($changed(en_SW) || $changed(spi_enable) || $changed(OTP) || $changed(UVLO) || $changed(latch_state) || $changed(latch_assert) || $changed(SS_done) || $changed(window_trip_SS) || $changed(window_trip) || $changed(hiccup_done))` | no assertion | true by construction |
| L60 | min_gap | `run_active stays low at least 2 clocks between pulses` | 2982 | `($past(rst_n) && $past(rst_n, 2) && $rose(run_active)) |-> (!$past(run_active, 2))` | a_run_active_decode, a_hard_fault_to_off, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off, a_run_holds, a_run_to_hiccup | implied |
| L61 | transitions | `state_out steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->3, 3->0, 3->1` | 29629 | `($past(rst_n) && $changed(state_out)) |-> ((($past(state_out) == pmic_types_pkg::S_OFF) && (state_out == pmic_types_pkg::S_SS)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_RUN)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_HICCUP)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_HICCUP)) || (($past(state_out) == pmic_types_pkg::S_HICCUP) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_HICCUP) && (state_out == pmic_types_pkg::S_SS)))` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off, a_hiccup_holds, a_hiccup_to_ss, a_run_holds, a_run_to_hiccup | implied |
| L62 | transitions | `next_state steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->1, 2->3, 3->0, 3->1` | 29447 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && ($past($past(rst_n)) && $changed(state_out)) |-> ((($past(state_out) == pmic_types_pkg::S_OFF) && (state_out == pmic_types_pkg::S_SS)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_RUN)) || (($past(state_out) == pmic_types_pkg::S_SS) && (state_out == pmic_types_pkg::S_HICCUP)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_SS)) || (($past(state_out) == pmic_types_pkg::S_RUN) && (state_out == pmic_types_pkg::S_HICCUP)) || (($past(state_out) == pmic_types_pkg::S_HICCUP) && (state_out == pmic_types_pkg::S_OFF)) || (($past(state_out) == pmic_types_pkg::S_HICCUP) && (state_out == pmic_types_pkg::S_SS)))` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_hiccup_holds, a_hiccup_to_ss | implied |
| L63 | implies_and | `(en && !ss_active) -> run_active` | 68387 | `(en && !ss_active) |-> run_active` | a_en_only_in_ss_or_run, a_run_active_decode, a_ss_active_decode | implied |
| L64 | implies_and | `(window_trip_SS && (next_state == 2'd1)) -> !en` | 6696 | `out_of_reset && $past(rst_n) && ($past(window_trip_SS) && (state_out == 2'd1)) |-> !$past(en)` | a_en_only_in_ss_or_run, a_hard_fault_to_off, a_ss_to_hiccup, a_run_holds, a_run_to_hiccup | implied |
| L65 | implies_and | `(!hiccup_done && (next_state == 2'd1)) -> !hiccup_active` | 31822 | `out_of_reset && $past(rst_n) && (!$past(hiccup_done) && (state_out == 2'd1)) |-> !$past(hiccup_active)` | a_hard_fault_to_off, a_hiccup_active_decode, a_hiccup_holds | implied |
| L66 | implies_and | `(!en && (next_state == 2'd3)) -> !run_active` | 56070 | `out_of_reset && $past(rst_n) && (!$past(en) && (state_out == 2'd3)) |-> !$past(run_active)` | a_en_high_when_allowed, a_hard_fault_to_off, a_run_active_decode | implied |
| L67 | implies_and | `(!en && (next_state inside {2'd1, 2'd3})) -> !ss_active` | 68618 | `out_of_reset && $past(rst_n) && (!$past(en) && (state_out inside {2'd1, 2'd3})) |-> !$past(ss_active)` | a_en_high_when_allowed, a_hard_fault_to_off, a_ss_active_decode | implied |
| L68 | implies_and | `(hiccup_done && (next_state == 2'd3)) -> en` | 7866 | `out_of_reset && $past(rst_n) && ($past(hiccup_done) && (state_out == 2'd3)) |-> $past(en)` | a_en_high_when_allowed, a_hard_fault_to_off, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss | implied |
| L69 | implies_and | `(!en && (next_state == 2'd3)) -> hiccup_active` | 56070 | `out_of_reset && $past(rst_n) && (!$past(en) && (state_out == 2'd3)) |-> $past(hiccup_active)` | a_en_high_when_allowed, a_hard_fault_to_off, a_hiccup_active_decode, a_off_holds_on_fault, a_off_to_ss | implied |
| L70 | implies_and | `(!ss_active && (next_state == 2'd2)) -> run_active` | 66507 | `out_of_reset && $past(rst_n) && (!$past(ss_active) && (state_out == 2'd2)) |-> $past(run_active)` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_run_active_decode, a_ss_active_decode, a_hiccup_holds, a_hiccup_to_ss | implied |
| L71 | implies_and | `(en && (next_state == 2'd1)) -> ss_active` | 50596 | `out_of_reset && $past(rst_n) && ($past(en) && (state_out == 2'd1)) |-> $past(ss_active)` | a_en_only_in_ss_or_run, a_hard_fault_to_off, a_ss_active_decode, a_run_holds, a_run_to_hiccup | implied |
| L72 | implies_and | `(!en && run_active) -> (next_state == 2'd0)` | 1351 | `out_of_reset && $past(rst_n) && (!$past(en) && $past(run_active)) |-> (state_out == 2'd0)` | a_en_high_when_allowed, a_hard_fault_to_off, a_run_active_decode | implied |
| L73 | implies_and | `(SS_done && (next_state == 2'd1)) -> !en` | 3867 | `out_of_reset && $past(rst_n) && ($past(SS_done) && (state_out == 2'd1)) |-> !$past(en)` | a_en_only_in_ss_or_run, a_hard_fault_to_off, a_ss_to_run, a_run_holds, a_run_to_hiccup, a_ss_to_hiccup | implied |
| L74 | implies_and | `(hiccup_done && (next_state == 2'd3)) -> !hiccup_active` | 7866 | `out_of_reset && $past(rst_n) && ($past(hiccup_done) && (state_out == 2'd3)) |-> !$past(hiccup_active)` | a_hard_fault_to_off, a_hiccup_active_decode, a_hiccup_to_ss | implied |
| L75 | implies_and | `(!window_trip && (next_state == 2'd3)) -> !run_active` | 39372 | `out_of_reset && $past(rst_n) && (!$past(window_trip) && (state_out == 2'd3)) |-> !$past(run_active)` | a_hard_fault_to_off, a_run_active_decode, a_run_holds | implied |
| L76 | implies_and | `(!window_trip_SS && (next_state == 2'd3)) -> !ss_active` | 35313 | `out_of_reset && $past(rst_n) && (!$past(window_trip_SS) && (state_out == 2'd3)) |-> !$past(ss_active)` | a_hard_fault_to_off, a_ss_active_decode, a_ss_holds, a_ss_to_run | implied |
| L77 | implies_and | `(!SS_done && (next_state == 2'd2)) -> run_active` | 34019 | `out_of_reset && $past(rst_n) && (!$past(SS_done) && (state_out == 2'd2)) |-> $past(run_active)` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_run_active_decode, a_ss_holds, a_hiccup_holds, a_hiccup_to_ss, a_ss_to_hiccup | implied |
| L78 | implies_and | `(window_trip && (next_state == 2'd2)) -> ss_active` | 1577 | `out_of_reset && $past(rst_n) && ($past(window_trip) && (state_out == 2'd2)) |-> $past(ss_active)` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_run_to_hiccup, a_ss_active_decode, a_hiccup_holds, a_hiccup_to_ss | implied |
| L79 | implies_and | `(!en && ss_active) -> (next_state == 2'd0)` | 1350 | `out_of_reset && $past(rst_n) && (!$past(en) && $past(ss_active)) |-> (state_out == 2'd0)` | a_en_high_when_allowed, a_hard_fault_to_off, a_ss_active_decode | implied |
| L80 | implies_and | `(window_trip && (next_state == 2'd2)) -> !run_active` | 1577 | `out_of_reset && $past(rst_n) && ($past(window_trip) && (state_out == 2'd2)) |-> !$past(run_active)` | a_hard_fault_to_off, a_run_active_decode, a_run_to_hiccup | implied |
| L81 | implies_and | `(!SS_done && (next_state == 2'd2)) -> !ss_active` | 34019 | `out_of_reset && $past(rst_n) && (!$past(SS_done) && (state_out == 2'd2)) |-> !$past(ss_active)` | a_hard_fault_to_off, a_ss_active_decode, a_ss_holds, a_ss_to_hiccup | implied |
| L82 | implies_and | `(window_trip_SS && (next_state == 2'd2)) -> run_active` | 11457 | `out_of_reset && $past(rst_n) && ($past(window_trip_SS) && (state_out == 2'd2)) |-> $past(run_active)` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_run_active_decode, a_ss_to_hiccup, a_hiccup_holds, a_hiccup_to_ss | implied |
| L83 | implies_and | `(window_trip_SS && (next_state inside {2'd1, 2'd2})) -> !ss_active` | 18153 | `out_of_reset && $past(rst_n) && ($past(window_trip_SS) && (state_out inside {2'd1, 2'd2})) |-> !$past(ss_active)` | a_hard_fault_to_off, a_ss_active_decode, a_ss_to_hiccup | implied |
| L84 | implies_and | `(SS_done && (next_state == 2'd1)) -> !ss_active` | 3867 | `out_of_reset && $past(rst_n) && ($past(SS_done) && (state_out == 2'd1)) |-> !$past(ss_active)` | a_hard_fault_to_off, a_ss_active_decode, a_ss_to_run, a_ss_to_hiccup | implied |
| L85 | next_and | `(window_trip_SS && ss_active) |=> !en` | 8374 | `$past(rst_n) && (window_trip_SS && ss_active) |=> !en` | a_en_only_in_ss_or_run, a_ss_active_decode, a_ss_to_hiccup, a_hard_fault_to_off, a_reset_pulse_lands_off | implied |
| L86 | next_and | `(hiccup_done && !en) |=> !hiccup_active` | 69522 | `$past(rst_n) && (hiccup_done && !en) |=> !hiccup_active` | a_en_high_when_allowed, a_hiccup_active_decode, a_hiccup_to_ss, a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off | implied |
| L87 | next_and | `(window_trip && !ss_active) |=> !run_active` | 72637 | `$past(rst_n) && (window_trip && !ss_active) |=> !run_active` | a_run_active_decode, a_run_to_hiccup, a_ss_active_decode, a_hard_fault_to_off, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off | implied |
| L88 | next_and | `(SS_done && en) |=> !ss_active` | 39471 | `$past(rst_n) && (SS_done && en) |=> !ss_active` | a_hard_fault_holds_en_low, a_en_high_when_allowed, a_en_only_in_ss_or_run, a_reset_means_off, a_ss_active_decode, a_ss_holds, a_ss_to_run, a_hard_fault_to_off, a_hiccup_active_decode, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off, a_run_active_decode, a_run_holds, a_run_to_hiccup, a_ss_to_hiccup | implied |
| L89 | next_and | `(!en && run_active) |=> (state_out == 2'd0)` | 1350 | `$past(rst_n) && (!en && run_active) |=> (state_out == 2'd0)` | a_en_high_when_allowed, a_hard_fault_to_off, a_reset_pulse_lands_off, a_run_active_decode | implied |
| L90 | next_and | `(window_trip && run_active) |=> !en` | 2388 | `$past(rst_n) && (window_trip && run_active) |=> !en` | a_en_only_in_ss_or_run, a_run_active_decode, a_run_to_hiccup, a_hard_fault_to_off, a_reset_pulse_lands_off | implied |
| L91 | next_and | `(hiccup_done && hiccup_active) |=> !hiccup_active` | 8793 | `$past(rst_n) && (hiccup_done && hiccup_active) |=> !hiccup_active` | a_hiccup_active_decode, a_hiccup_to_ss, a_hard_fault_to_off, a_reset_pulse_lands_off | implied |
| L92 | next_and | `(!SS_done && window_trip) |=> !run_active` | 62439 | `$past(rst_n) && (!SS_done && window_trip) |=> !run_active` | a_run_active_decode, a_run_holds, a_run_to_hiccup, a_ss_holds, a_ss_to_run, a_en_high_when_allowed, a_en_only_in_ss_or_run, a_hard_fault_to_off, a_hiccup_active_decode, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_means_off, a_reset_pulse_lands_off, a_ss_active_decode, a_ss_to_hiccup | implied |
| L93 | next_and | `(window_trip_SS && en) |=> !ss_active` | 19352 | `$past(rst_n) && (window_trip_SS && en) |=> !ss_active` | a_hard_fault_holds_en_low, a_en_high_when_allowed, a_en_only_in_ss_or_run, a_reset_means_off, a_ss_active_decode, a_ss_to_hiccup, a_ss_holds, a_ss_to_run, a_hard_fault_to_off, a_hiccup_active_decode, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off, a_run_active_decode, a_run_holds, a_run_to_hiccup | implied |
| L94 | next_and | `(!en && ss_active) |=> (state_out == 2'd0)` | 1350 | `$past(rst_n) && (!en && ss_active) |=> (state_out == 2'd0)` | a_en_high_when_allowed, a_hard_fault_to_off, a_reset_pulse_lands_off, a_ss_active_decode | implied |
| L95 | next_and | `(window_trip_SS && window_trip) |=> !run_active` | 23665 | `$past(rst_n) && (window_trip_SS && window_trip) |=> !run_active` | a_run_active_decode, a_run_to_hiccup, a_ss_to_hiccup, a_hard_fault_to_off, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_pulse_lands_off | implied |
| L96 | next_and | `(window_trip_SS && ss_active) |=> !ss_active` | 8374 | `$past(rst_n) && (window_trip_SS && ss_active) |=> !ss_active` | a_ss_active_decode, a_ss_to_hiccup, a_hard_fault_to_off, a_reset_pulse_lands_off | implied |
| L97 | next_and | `(window_trip && run_active) |=> !run_active` | 2388 | `$past(rst_n) && (window_trip && run_active) |=> !run_active` | a_run_active_decode, a_run_to_hiccup, a_hard_fault_to_off, a_reset_pulse_lands_off | implied |
| L98 | next_and | `(SS_done && ss_active) |=> !ss_active` | 5868 | `$past(rst_n) && (SS_done && ss_active) |=> !ss_active` | a_ss_active_decode, a_ss_holds, a_ss_to_run, a_en_high_when_allowed, a_en_only_in_ss_or_run, a_hard_fault_to_off, a_hiccup_active_decode, a_hiccup_holds, a_hiccup_to_ss, a_off_holds_on_fault, a_off_to_ss, a_reset_means_off, a_reset_pulse_lands_off, a_run_active_decode, a_run_holds, a_run_to_hiccup, a_ss_to_hiccup | implied |
| L99 | next_and | `(!en && ss_active) |=> !ss_active` | 1350 | `$past(rst_n) && (!en && ss_active) |=> !ss_active` | a_en_high_when_allowed, a_ss_active_decode, a_hard_fault_to_off, a_reset_pulse_lands_off | implied |
| L100 | next_and | `(SS_done && (next_state == 2'd2)) |=> run_active` | 35746 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && ($past(SS_done) && (state_out == 2'd2)) |=> (!(out_of_reset) || ($past(run_active)))` | a_run_active_decode | implied |
| L101 | next_and | `(hiccup_done && (next_state == 2'd2)) |=> run_active` | 25129 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && ($past(hiccup_done) && (state_out == 2'd2)) |=> (!(out_of_reset) || ($past(run_active)))` | a_run_active_decode | implied |
| L102 | next_and | `(window_trip_SS && (next_state == 2'd2)) |=> run_active` | 11443 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && ($past(window_trip_SS) && (state_out == 2'd2)) |=> (!(out_of_reset) || ($past(run_active)))` | a_run_active_decode | implied |
| L103 | next_and | `(!run_active && (next_state == 2'd2)) |=> run_active` | 3294 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (!$past(run_active) && (state_out == 2'd2)) |=> (!(out_of_reset) || ($past(run_active)))` | a_run_active_decode | implied |
| L104 | next_and | `(ss_active && (next_state == 2'd2)) |=> run_active` | 3294 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && ($past(ss_active) && (state_out == 2'd2)) |=> (!(out_of_reset) || ($past(run_active)))` | a_run_active_decode | implied |
| L105 | next_and | `(window_trip && (next_state == 2'd2)) |=> run_active` | 1576 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && ($past(window_trip) && (state_out == 2'd2)) |=> (!(out_of_reset) || ($past(run_active)))` | a_run_active_decode | implied |
| L106 | cond_load | `!run_active |=> state_out == $past(next_state)` | 310506 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && !$past(run_active) |=> (!(out_of_reset && $past(out_of_reset)) || (($past(state_out) == $past(state_out))))` | no assertion | true by construction |
| L107 | cond_load | `!en |=> state_out == $past(next_state)` | 250182 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && !$past(en) |=> (!(out_of_reset && $past(out_of_reset)) || (($past(state_out) == $past(state_out))))` | no assertion | true by construction |
| L108 | change_follows | `ss_active changes only 0 clocks after a change of state_out` | 25017 | `($past(rst_n) && $changed(ss_active)) |-> $changed(state_out)` | a_ss_active_decode | implied |
| L109 | change_follows | `ss_active changes only 1 clock after a change of next_state` | 25017 | `out_of_reset && $past(out_of_reset) && $past(out_of_reset, 2) && $past(rst_n) && ($past($past(rst_n)) && $past($past(rst_n), 2) && $changed($past(ss_active))) |-> ($past(state_out, 1) != $past(state_out, 2))` | a_ss_active_decode | implied |
| L110 | change_follows | `run_active changes only 0 clocks after a change of state_out` | 6523 | `($past(rst_n) && $changed(run_active)) |-> $changed(state_out)` | a_run_active_decode | implied |
| L111 | change_follows | `hiccup_active changes only 0 clocks after a change of state_out` | 19344 | `($past(rst_n) && $changed(hiccup_active)) |-> $changed(state_out)` | a_hiccup_active_decode | implied |
| L112 | change_follows | `hiccup_active changes only 1 clock after a change of next_state` | 19344 | `out_of_reset && $past(out_of_reset) && $past(out_of_reset, 2) && $past(rst_n) && ($past($past(rst_n)) && $past($past(rst_n), 2) && $changed($past(hiccup_active))) |-> ($past(state_out, 1) != $past(state_out, 2))` | a_hiccup_active_decode | implied |
| L113 | change_follows | `en_from_state changes only 0 clocks after a change of state_out` | 24952 | `($past(rst_n) && $changed(((state_out == 2'd1) || (state_out == 2'd2)))) |-> $changed(state_out)` | no assertion | true by construction |
| L114 | cond_step | `(!run_active && (next_state == 2'd2)) |=> state_out == $past(state_out) + 1` | 3294 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (!$past(run_active) && (state_out == 2'd2)) |=> (!(out_of_reset && $past(out_of_reset)) || ((($past(state_out) == $past($past(state_out)) + 1'b1))))` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss, a_run_active_decode, a_hiccup_holds, a_hiccup_to_ss | implied |
| L115 | cond_step | `(run_active && (next_state == 2'd3)) |=> state_out == $past(state_out) + 1` | 1878 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && ($past(run_active) && (state_out == 2'd3)) |=> (!(out_of_reset && $past(out_of_reset)) || ((($past(state_out) == $past($past(state_out)) + 1'b1))))` | a_run_active_decode | implied |
| L116 | cond_step | `!g_en |=> next_state == $past(next_state) + 1 or 0` | 136188 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && !$past((en_SW && spi_enable)) |=> (!(out_of_reset && $past(out_of_reset)) || (((state_out == $past(state_out) + 1'b1) || (state_out == '0))))` | a_hard_fault_to_off, a_off_holds_on_fault, a_off_to_ss | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `next_state` | internal | 2 | N2 | - | no definition over the checker's ports was found |

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `next_state changes only on the clock after !OTP` (29447; broken at shadow clock 10479); changes_only_when `next_state changes only on the clock after !UVLO` (29447; broken at shadow clock 1675); changes_only_when `g_en changes only on the clock after spi_enable` (8661; broken at shadow clock 1988); pulse_width `ss_active is high at most 8 clocks at a time` (3127; broken at shadow clock 490); next `OTP |=> (next_state == 2'd0)` (2058; broken at shadow clock 10479); next `!spi_enable |=> !g_en` (2054; broken at shadow clock 1988); next `UVLO |=> (next_state == 2'd0)` (2054; broken at shadow clock 1675); next `latch_assert |=> (next_state == 2'd0)` (2054; broken at shadow clock 4879); next `latch_state |=> (next_state == 2'd0)` (2054; broken at shadow clock 3692); pulse_width `hiccup_active is high at most 5 clocks at a time` (1050; broken at shadow clock 565); min_gap `hiccup_active stays low at least 2 clocks between pulses` (1049; broken at shadow clock 954); pulse_width `run_active is high at most 8 clocks at a time` (1039; broken at shadow clock 520)

- holds only on the shadow traces: past `state_out == $past(next_state)` (366701; broken at testbench clock 165); next `(next_state == 2'd2) |=> (state_out == 2'd2)` (68681; broken at testbench clock 165); next `(next_state == 2'd2) |=> run_active` (68681; broken at testbench clock 165); transitions `next_state steps only 0->1, 1->0, 1->2, 1->3, 2->0, 2->3, 3->0, 3->1` (21114; broken at testbench clock 165)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | change_follows | `state_out changes only 1 clock after a change of next_state` | 29629 (delay 1; restated: next_state as state_out one clock later) | 1 time, only after an unsampled pulse | E1 | `out_of_reset && $past(out_of_reset) && $past(out_of_reset, 2) && $past(rst_n) && ($past($past(rst_n)) && $past($past(rst_n), 2) && $changed($past(state_out))) |-> ($past(state_out, 1) != $past(state_out, 2))` |
| N2 | past | `state_out == $past(next_state)` | 380179 | 1 time, only after an unsampled pulse | E1 | not expressible: the checker has no next_state |
| N3 | transitions | `next_state never steps 2 -> 1` | 29447 (restated: next_state as state_out one clock later) | 1 time, only after an unsampled pulse | E1 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && ($past($past(rst_n)) && ($past(state_out) == pmic_types_pkg::S_RUN)) |-> (state_out != pmic_types_pkg::S_SS)` |
| N4 | next | `(next_state == 2'd2) |=> run_active` | 69739 (restated: next_state as state_out one clock later) | 1 time, only after an unsampled pulse | E1 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> (!(out_of_reset) || ($past(run_active)))` |
| N5 | next | `(next_state == 2'd2) |=> (state_out == 2'd2)` | 69739 (restated: next_state as state_out one clock later) | 1 time, only after an unsampled pulse | E1 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> (!(out_of_reset) || (($past(state_out) == 2'd2)))` |
| N6 | next | `(next_state == 2'd2) |=> en_from_state` | 69739 (restated: en_from_state as ((state_out == 2'd1) || (state_out == 2'd2)), next_state as state_out one clock later (en_from_state defined on the value combinations the traces reached)) | 1 time, only after an unsampled pulse | E1 | `out_of_reset && $past(out_of_reset) && $past(rst_n) && $past($past(rst_n)) && (state_out == 2'd2) |=> (!(out_of_reset) || ($past(((state_out == 2'd1) || (state_out == 2'd2)))))` |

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
