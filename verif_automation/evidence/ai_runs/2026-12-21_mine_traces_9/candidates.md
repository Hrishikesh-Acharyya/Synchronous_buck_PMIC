# Trace-mined candidates for `input_debounce` - 2026-12-21 - commit 2b9f381

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 132 | 123 | 9 | ASSERT_CLKS=5, RELEASE_CLKS=3, RESET_VALUE=1, CNT_MAX=5, CNT_W=3 |
| shadow | shadow seeds 1-4 | 12010 | 11890 | 120 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |
| shadow_r2 | shadow seeds 5-8 | 24015 | 23814 | 201 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |
| shadow_r3 | shadow seeds 9-12 | 48017 | 47654 | 363 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `flag_in` (input, 1 bit), `flag_out` (output, 1 bit), `disagree_counter` (internal, 3 to 4 bit), `target_clks` (internal, 3 to 4 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 2 | 0 |
| next | 3 | 0 |
| holds_until | 2 | 0 |
| changes_need_input | 3 | 0 |
| pulse_width | 1 | 0 |
| min_gap | 1 | 1 |
| next_and | 8 | 0 |
| change_follows | 2 | 0 |
| **total** | 22 | 1 |

Not listed: 3 a three-signal rule merged into one over a set of values; 5 a weaker cause of a listed stability rule; 5 a weaker consequent of a listed implication; 4 implied through another listed implication; 5 the contrapositive of a listed implication.

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `target_clks == ((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS)` (2 combinations seen).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `target_clks <= ASSERT_CLKS` | 83481 (distinct 4; restated: target_clks as ((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) (target_clks defined on the value combinations the traces reached)) | `((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) <= ASSERT_CLKS` |
| M2 | range | `target_clks >= RELEASE_CLKS` | 83481 (distinct 4; restated: target_clks as ((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) (target_clks defined on the value combinations the traces reached)) | `((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) >= RELEASE_CLKS` |
| M3 | next | `(disagree_counter == RELEASE_CLKS) |=> !flag_out` | 2070 | `$past(rst_n) && (dut_disagree_counter == RELEASE_CLKS) |=> !flag_out` |
| M4 | next | `(disagree_counter == 5) |=> !flag_out` | 1920 | `$past(rst_n) && (dut_disagree_counter == 5) |=> !flag_out` |
| M5 | next | `(disagree_counter == 6) |=> !flag_out` | 1800 | `$past(rst_n) && (dut_disagree_counter == 6) |=> !flag_out` |
| M6 | holds_until | `flag_out, once true, ends only on the clock after !flag_in` | 33615 (ends 1678) | `$past(rst_n) && flag_out && flag_in |=> flag_out` |
| M7 | holds_until | `!flag_out, once true, ends only on the clock after flag_in` | 49866 (ends 1522) | `$past(rst_n) && !flag_out && !flag_in |=> !flag_out` |
| M8 | changes_need_input | `flag_out changes only within 8 clocks of a change of an input` | 3057 (delay 8) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past(rst_n, 9) && $changed(flag_out)) |-> ($changed(flag_in) || ($past(flag_in, 1) != $past(flag_in, 2)) || ($past(flag_in, 2) != $past(flag_in, 3)) || ($past(flag_in, 3) != $past(flag_in, 4)) || ($past(flag_in, 4) != $past(flag_in, 5)) || ($past(flag_in, 5) != $past(flag_in, 6)) || ($past(flag_in, 6) != $past(flag_in, 7)) || ($past(flag_in, 7) != $past(flag_in, 8)) || ($past(flag_in, 8) != $past(flag_in, 9)))` |
| M9 | changes_need_input | `disagree_counter changes only within 8 clocks of a change of an input` | 24600 (delay 8) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past(rst_n, 9) && $changed(dut_disagree_counter)) |-> ($changed(flag_in) || ($past(flag_in, 1) != $past(flag_in, 2)) || ($past(flag_in, 2) != $past(flag_in, 3)) || ($past(flag_in, 3) != $past(flag_in, 4)) || ($past(flag_in, 4) != $past(flag_in, 5)) || ($past(flag_in, 5) != $past(flag_in, 6)) || ($past(flag_in, 6) != $past(flag_in, 7)) || ($past(flag_in, 7) != $past(flag_in, 8)) || ($past(flag_in, 8) != $past(flag_in, 9)))` |
| M10 | changes_need_input | `target_clks changes only within 0 clocks of a change of an input` | 6192 (delay 0; restated: target_clks as ((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) (target_clks defined on the value combinations the traces reached)) | `($past(rst_n) && $changed(((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS))) |-> ($changed(flag_in))` |
| M11 | pulse_width | `flag_out is high at least 3 clocks at a time` | 1799 (pulses 1799) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $fell(flag_out)) |-> ($past(flag_out, 2) && $past(flag_out, 3))` |
| M12 | min_gap | `flag_out stays low at least 5 clocks between pulses` | 1522 (gaps 1522) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $rose(flag_out)) |-> (!$past(flag_out, 2) && !$past(flag_out, 3) && !$past(flag_out, 4) && !$past(flag_out, 5))` |
| M13 | next_and | `(!flag_in && (disagree_counter == 3)) |=> !flag_out` | 1829 | `$past(rst_n) && (!flag_in && (dut_disagree_counter == 3)) |=> !flag_out` |
| M14 | next_and | `(flag_in && (disagree_counter == 7)) |=> flag_out` | 1518 | `$past(rst_n) && (flag_in && (dut_disagree_counter == 7)) |=> flag_out` |
| M15 | next_and | `(!flag_in && !flag_out) |=> (disagree_counter == 0)` | 33412 | `$past(rst_n) && (!flag_in && !flag_out) |=> (dut_disagree_counter == 0)` |
| M16 | next_and | `(flag_in && (disagree_counter == 5)) |=> (disagree_counter == 6)` | 1807 | `$past(rst_n) && (flag_in && (dut_disagree_counter == 5)) |=> (dut_disagree_counter == 6)` |
| M17 | next_and | `(flag_in && (disagree_counter == 6)) |=> (disagree_counter == 7)` | 1653 | `$past(rst_n) && (flag_in && (dut_disagree_counter == 6)) |=> (dut_disagree_counter == 7)` |
| M18 | next_and | `(flag_in && flag_out) |=> (disagree_counter == 0)` | 25900 | `$past(rst_n) && (flag_in && flag_out) |=> (dut_disagree_counter == 0)` |
| M19 | next_and | `(!flag_in && (disagree_counter inside {3, 4, 5, 6})) |=> (disagree_counter == 0)` | 2232 | `$past(rst_n) && (!flag_in && (dut_disagree_counter inside {3, 4, 5, 6})) |=> (dut_disagree_counter == 0)` |
| M20 | next_and | `(!flag_in && (disagree_counter == RELEASE_CLKS)) |=> (disagree_counter == 0)` | 142 | `$past(rst_n) && (!flag_in && (dut_disagree_counter == RELEASE_CLKS)) |=> (dut_disagree_counter == 0)` |
| M21 | change_follows | `flag_out changes only 0 clocks after a change of disagree_counter` | 3200 (delay 0) | `($past(rst_n) && $changed(flag_out)) |-> $changed(dut_disagree_counter)` |
| M22 | change_follows | `target_clks changes only 0 clocks after a change of flag_in (and after every one)` | 6192 (delay 0; restated: target_clks as ((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) (target_clks defined on the value combinations the traces reached)) | `($past(rst_n) && $changed(((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS))) |-> $changed(flag_in)` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion.

<details><summary>11 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | range | `disagree_counter <= 7` | 83481 | `dut_disagree_counter <= 7` | a_counter_below_cnt_max | implied |
| L2 | implies | `(disagree_counter == RELEASE_CLKS) -> !flag_out` | 2075 | `(dut_disagree_counter == RELEASE_CLKS) |-> !flag_out` | a_long_count_is_assert_window | implied |
| L3 | implies | `(disagree_counter == 4) -> !flag_out` | 2075 | `(dut_disagree_counter == 4) |-> !flag_out` | a_long_count_is_assert_window | implied |
| L4 | implies | `(disagree_counter == 5) -> !flag_out` | 1923 | `(dut_disagree_counter == 5) |-> !flag_out` | a_counter_below_cnt_max, a_long_count_is_assert_window | implied |
| L5 | implies | `(disagree_counter == 6) -> !flag_out` | 1807 | `(dut_disagree_counter == 6) |-> !flag_out` | a_counter_below_cnt_max, a_long_count_is_assert_window | implied |
| L6 | implies | `(disagree_counter == 7) -> !flag_out` | 1653 | `(dut_disagree_counter == 7) |-> !flag_out` | a_counter_below_cnt_max, a_long_count_is_assert_window | implied |
| L7 | next | `(disagree_counter == 7) |=> (disagree_counter == 0)` | 1643 | `$past(rst_n) && (dut_disagree_counter == 7) |=> (dut_disagree_counter == 0)` | a_counter_below_cnt_max, a_counter_steps_or_clears | implied |
| L8 | changes_with | `flag_out changes only on a clock where (disagree_counter == 0)` | 3200 | `($past(rst_n) && $changed(flag_out)) |-> (dut_disagree_counter == 0)` | a_counter_clear_on_flip | implied |
| L9 | counter_step | `disagree_counter steps only by hold, +1, clear to 0` | 20692 | `$past(rst_n) |-> ((dut_disagree_counter == $past(dut_disagree_counter)) || (dut_disagree_counter == $past(dut_disagree_counter) + 1'b1) || (dut_disagree_counter == '0))` | a_counter_steps_or_clears | implied |
| L10 | next_and | `(flag_out && (disagree_counter == 3)) |=> (disagree_counter == 0)` | 1794 | `$past(rst_n) && (flag_out && (dut_disagree_counter == 3)) |=> (dut_disagree_counter == 0)` | a_long_count_is_assert_window, a_counter_clear_on_flip, a_counter_steps_or_clears | implied |
| L11 | cond_step | `!flag_out |=> disagree_counter == $past(disagree_counter) + 1 or 0` | 49710 | `$past(rst_n) && !flag_out |=> ((dut_disagree_counter == $past(dut_disagree_counter) + 1'b1) || (dut_disagree_counter == '0))` | a_counter_steps_or_clears | implied |

</details>

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the shadow traces: pulse_width `flag_out is high at least 4 clocks at a time` (1792; broken at testbench clock 82); min_gap `flag_out stays low at least 8 clocks between pulses` (1518; broken at testbench clock 11)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | min_gap | `flag_out stays low at least 8 clocks between pulses` | 1522 (gaps 1522) | 2 times | E1, E2 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $rose(flag_out)) |-> (!$past(flag_out, 2) && !$past(flag_out, 3) && !$past(flag_out, 4) && !$past(flag_out, 5) && !$past(flag_out, 6) && !$past(flag_out, 7) && !$past(flag_out, 8))` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 11 (VCD time 230000), 8 clocks into its run of counted clocks after a reset; breaks N1.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
flag_in            0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   0   0
flag_out           1   1   1   0   0   0   0   0   1   1   1   1   1   1   1   1   1
disagree_counter   0   1   2   0   1   2   3   4   0   0   0   0   0   0   0   0   1
target_clks        3   3   3   5   5   5   5   5   5   5   5   5   5   5   5   3   3
```

**E2** - trace `testbench`, clock 55 (VCD time 1110000), 52 clocks into its run of counted clocks after a reset; breaks N1.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
flag_in            0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   0   0
flag_out           1   1   1   0   0   0   0   0   1   1   1   1   1   1   1   1   1
disagree_counter   0   1   2   0   1   2   3   4   0   0   0   0   0   0   0   0   1
target_clks        3   3   3   5   5   5   5   5   5   5   5   5   5   5   5   3   3
```
