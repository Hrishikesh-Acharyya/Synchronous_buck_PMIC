# Trace-mined candidates for `input_debounce` - 2026-12-21 - commit 69bceb0

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 132 | 123 | 9 | ASSERT_CLKS=5, RELEASE_CLKS=3, RESET_VALUE=1, CNT_MAX=5, CNT_W=3 |
| testbench_u_dut_sym | testbench seeds 1 | 132 | 123 | 9 | ASSERT_CLKS=8, RELEASE_CLKS=8, RESET_VALUE=0, CNT_MAX=8, CNT_W=4 |
| shadow | shadow seeds 1-4 | 12010 | 11890 | 120 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |
| shadow_r2 | shadow seeds 5-8 | 24015 | 23814 | 201 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |
| shadow_r3 | shadow seeds 9-12 | 48017 | 47654 | 363 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `flag_in` (input, 1 bit), `flag_out` (output, 1 bit), `disagree_counter` (internal, 3 to 4 bit), `target_clks` (internal, 3 to 4 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| implies | 0 | 4 |
| changes_need_input | 2 | 0 |
| min_gap | 0 | 1 |
| implies_and | 1 | 0 |
| next_and | 3 | 3 |
| **total** | 6 | 8 |

Not listed: 2 a next-clock near-rule whose same-clock twin shows the same breaks; 4 a three-signal rule merged into one over a set of values; 2 a weaker cause of a listed stability rule; 3 the contrapositive of a listed implication.

Definitions (since): signals the checker has no port for, each a function of signals it can see on every counted clock - on the value combinations the traces reached, a combination never reached being a don't-care. Every candidate and anomaly over such a signal is drafted with the function in its place (its note says restated): `target_clks == ((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS)` (2 combinations seen).

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | changes_need_input | `flag_out changes only within 8 clocks of a change of an input` | 3061 (delay 8) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past(rst_n, 9) && $changed(flag_out)) |-> ($changed(flag_in) || ($past(flag_in, 1) != $past(flag_in, 2)) || ($past(flag_in, 2) != $past(flag_in, 3)) || ($past(flag_in, 3) != $past(flag_in, 4)) || ($past(flag_in, 4) != $past(flag_in, 5)) || ($past(flag_in, 5) != $past(flag_in, 6)) || ($past(flag_in, 6) != $past(flag_in, 7)) || ($past(flag_in, 7) != $past(flag_in, 8)) || ($past(flag_in, 8) != $past(flag_in, 9)))` |
| M2 | changes_need_input | `disagree_counter changes only within 8 clocks of a change of an input` | 24645 (delay 8) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past(rst_n, 9) && $changed(dut_disagree_counter)) |-> ($changed(flag_in) || ($past(flag_in, 1) != $past(flag_in, 2)) || ($past(flag_in, 2) != $past(flag_in, 3)) || ($past(flag_in, 3) != $past(flag_in, 4)) || ($past(flag_in, 4) != $past(flag_in, 5)) || ($past(flag_in, 5) != $past(flag_in, 6)) || ($past(flag_in, 6) != $past(flag_in, 7)) || ($past(flag_in, 7) != $past(flag_in, 8)) || ($past(flag_in, 8) != $past(flag_in, 9)))` |
| M3 | implies_and | `(flag_in && (disagree_counter inside {4, 5, 6, 7})) -> !flag_out` | 6942 | `(flag_in && (dut_disagree_counter inside {4, 5, 6, 7})) |-> !flag_out` |
| M4 | next_and | `(flag_in && (disagree_counter inside {5, 6})) |=> !flag_out` | 3466 | `$past(rst_n) && (flag_in && (dut_disagree_counter inside {5, 6})) |=> !flag_out` |
| M5 | next_and | `(flag_in && (disagree_counter == 5)) |=> (disagree_counter == 6)` | 1810 | `$past(rst_n) && (flag_in && (dut_disagree_counter == 5)) |=> (dut_disagree_counter == 6)` |
| M6 | next_and | `(flag_in && (disagree_counter == 6)) |=> (disagree_counter == 7)` | 1656 | `$past(rst_n) && (flag_in && (dut_disagree_counter == 6)) |=> (dut_disagree_counter == 7)` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>23 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | range | `disagree_counter <= 7` | 83604 | `dut_disagree_counter <= 7` | a_counter_below_cnt_max | implied |
| L2 | range | `target_clks <= ASSERT_CLKS` | 83604 | `((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) <= ASSERT_CLKS` | no assertion | true by construction |
| L3 | range | `target_clks >= RELEASE_CLKS` | 83604 | `((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) >= RELEASE_CLKS` | no assertion | true by construction |
| L4 | implies | `flag_in -> (target_clks == ASSERT_CLKS)` | 42398 | `flag_in |-> (((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) == ASSERT_CLKS)` | no assertion | true by construction |
| L5 | implies | `(disagree_counter == RELEASE_CLKS) -> !flag_out` | 2075 | `(dut_disagree_counter == RELEASE_CLKS) |-> !flag_out` | a_long_count_is_assert_window, a_counter_below_cnt_max | implied |
| L6 | implies | `!flag_in -> (target_clks == RELEASE_CLKS)` | 41206 | `!flag_in |-> (((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS) == RELEASE_CLKS)` | no assertion | true by construction |
| L7 | next | `(disagree_counter == RELEASE_CLKS) |=> !flag_out` | 2070 | `$past(rst_n) && (dut_disagree_counter == RELEASE_CLKS) |=> !flag_out` | a_long_count_is_assert_window, a_counter_counts_disagreement, a_flag_out_faithful, a_counter_below_cnt_max | implied but after an unsampled reset pulse |
| L8 | next | `(disagree_counter == 7) |=> (disagree_counter == 0)` | 1648 | `$past(rst_n) && (dut_disagree_counter == 7) |=> (dut_disagree_counter == 0)` | a_counter_below_cnt_max, a_counter_steps_or_clears | implied |
| L9 | holds_until | `flag_out, once true, ends only on the clock after !flag_in` | 33663 | `$past(rst_n) && flag_out && flag_in |=> flag_out` | a_flag_out_qualified, a_flag_out_faithful | implied |
| L10 | holds_until | `!flag_out, once true, ends only on the clock after flag_in` | 49941 | `$past(rst_n) && !flag_out && !flag_in |=> !flag_out` | a_flag_out_faithful, a_flag_out_qualified | implied |
| L11 | changes_with | `flag_out changes only on a clock where (disagree_counter == 0)` | 3205 | `($past(rst_n) && $changed(flag_out)) |-> (dut_disagree_counter == 0)` | a_counter_clear_on_flip | implied |
| L12 | changes_need_input | `target_clks changes only within 0 clocks of a change of an input` | 6192 | `($past(rst_n) && $changed(((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS))) |-> ($changed(flag_in))` | no assertion | true by construction |
| L13 | pulse_width | `flag_out is high at least 3 clocks at a time` | 1802 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $fell(flag_out)) |-> ($past(flag_out, 2) && $past(flag_out, 3))` | a_counter_clear_on_flip, a_counter_counts_disagreement, a_flag_out_qualified, a_flag_out_faithful, a_agree_high_clears_counter | implied but after an unsampled reset pulse |
| L14 | min_gap | `flag_out stays low at least 5 clocks between pulses` | 1523 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $rose(flag_out)) |-> (!$past(flag_out, 2) && !$past(flag_out, 3) && !$past(flag_out, 4) && !$past(flag_out, 5))` | a_counter_clear_on_flip, a_flag_out_faithful, a_agree_low_clears_counter, a_counter_counts_disagreement, a_flag_out_qualified | implied but after an unsampled reset pulse |
| L15 | counter_step | `disagree_counter steps only by hold, +1, clear to 0` | 20742 | `$past(rst_n) |-> ((dut_disagree_counter == $past(dut_disagree_counter)) || (dut_disagree_counter == $past(dut_disagree_counter) + 1'b1) || (dut_disagree_counter == '0))` | a_counter_steps_or_clears | implied |
| L16 | next_and | `(flag_in && (disagree_counter == 7)) |=> flag_out` | 1521 | `$past(rst_n) && (flag_in && (dut_disagree_counter == 7)) |=> flag_out` | a_counter_below_cnt_max, a_assert_terminal_count_flips, a_flag_out_faithful, a_abandoned_assert_count_cleared, a_agree_high_clears_counter, a_counter_clear_on_flip, a_counter_steps_or_clears | implied but after an unsampled reset pulse |
| L17 | next_and | `(!flag_in && !flag_out) |=> (disagree_counter == 0)` | 33450 | `$past(rst_n) && (!flag_in && !flag_out) |=> (dut_disagree_counter == 0)` | a_agree_low_clears_counter | implied |
| L18 | next_and | `(!flag_in && (disagree_counter == 7)) |=> !flag_out` | 127 | `$past(rst_n) && (!flag_in && (dut_disagree_counter == 7)) |=> !flag_out` | a_counter_below_cnt_max, a_flag_out_faithful, a_release_terminal_count_flips, a_abandoned_assert_count_cleared, a_agree_high_clears_counter, a_counter_clear_on_flip, a_counter_steps_or_clears | implied |
| L19 | next_and | `(flag_in && flag_out) |=> (disagree_counter == 0)` | 25927 | `$past(rst_n) && (flag_in && flag_out) |=> (dut_disagree_counter == 0)` | a_agree_high_clears_counter | implied |
| L20 | next_and | `(!flag_in && (disagree_counter == RELEASE_CLKS)) |=> (disagree_counter == 0)` | 142 | `$past(rst_n) && (!flag_in && (dut_disagree_counter == RELEASE_CLKS)) |=> (dut_disagree_counter == 0)` | a_abandoned_assert_count_cleared | implied |
| L21 | change_follows | `flag_out changes only 0 clocks after a change of disagree_counter` | 3205 | `($past(rst_n) && $changed(flag_out)) |-> $changed(dut_disagree_counter)` | a_counter_steps_or_clears, a_counter_counts_disagreement, a_flag_out_qualified | implied but after an unsampled reset pulse |
| L22 | change_follows | `target_clks changes only 0 clocks after a change of flag_in` | 6192 | `($past(rst_n) && $changed(((!flag_in) ? RELEASE_CLKS : ASSERT_CLKS))) |-> $changed(flag_in)` | no assertion | true by construction |
| L23 | cond_step | `!flag_out |=> disagree_counter == $past(disagree_counter) + 1 or 0` | 49783 | `$past(rst_n) && !flag_out |=> ((dut_disagree_counter == $past(dut_disagree_counter) + 1'b1) || (dut_disagree_counter == '0))` | a_counter_steps_or_clears | implied |

</details>

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: neq `disagree_counter != target_clks` (246; broken at shadow clock 446)

- holds only on the shadow traces: pulse_width `flag_out is high at least 4 clocks at a time` (1792; broken at testbench clock 82); min_gap `flag_out stays low at least 8 clocks between pulses` (1518; broken at testbench clock 11)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | min_gap | `flag_out stays low at least 8 clocks between pulses` | 1523 (gaps 1523) | 2 times | E1, E2 | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $rose(flag_out)) |-> (!$past(flag_out, 2) && !$past(flag_out, 3) && !$past(flag_out, 4) && !$past(flag_out, 5) && !$past(flag_out, 6) && !$past(flag_out, 7) && !$past(flag_out, 8))` |
| N2 | implies | `(disagree_counter == 4) -> !flag_out` | 2082 | 2 times | E3, E5 | `(dut_disagree_counter == 4) |-> !flag_out` |
| N3 | implies | `(disagree_counter == 5) -> !flag_out` | 1929 | 2 times | E3, E5 | `(dut_disagree_counter == 5) |-> !flag_out` |
| N4 | implies | `(disagree_counter == 6) -> !flag_out` | 1812 | 2 times | E3, E5 | `(dut_disagree_counter == 6) |-> !flag_out` |
| N5 | implies | `(disagree_counter == 7) -> !flag_out` | 1658 | 2 times | E4, E6 | `(dut_disagree_counter == 7) |-> !flag_out` |
| N6 | next_and | `(!flag_in && (disagree_counter == 3)) |=> !flag_out` | 1831 | 2 times | E3, E5 | `$past(rst_n) && (!flag_in && (dut_disagree_counter == 3)) |=> !flag_out` |
| N7 | next_and | `(!flag_in && (disagree_counter == 3)) |=> (disagree_counter == 0)` | 1831 | 2 times | E3, E5 | `$past(rst_n) && (!flag_in && (dut_disagree_counter == 3)) |=> (dut_disagree_counter == 0)` |
| N8 | next_and | `(flag_out && (disagree_counter == 3)) |=> (disagree_counter == 0)` | 1797 | 2 times | E3, E5 | `$past(rst_n) && (flag_out && (dut_disagree_counter == 3)) |=> (dut_disagree_counter == 0)` |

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

**E3** - trace `testbench_u_dut_sym`, clock 22 (VCD time 450000), 19 clocks into its run of counted clocks after a reset; breaks N2, N3, N4, N6, N7, N8.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
flag_in            1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   1
flag_out           1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
disagree_counter   0   0   0   0   0   1   2   3   4   5   6   7   0   0   0   0   0
target_clks        8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8
```

**E4** - trace `testbench_u_dut_sym`, clock 25 (VCD time 510000), 22 clocks into its run of counted clocks after a reset; breaks N5.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
flag_in            1   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
flag_out           1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
disagree_counter   0   0   1   2   3   4   5   6   7   0   0   0   0   0   1   2   3
target_clks        8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8
```

**E5** - trace `testbench_u_dut_sym`, clock 66 (VCD time 1330000), 63 clocks into its run of counted clocks after a reset; breaks N2, N3, N4, N6, N7, N8.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
flag_in            1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   1
flag_out           1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0   0
disagree_counter   0   0   0   0   0   1   2   3   4   5   6   7   0   0   0   0   0
target_clks        8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8
```

**E6** - trace `testbench_u_dut_sym`, clock 69 (VCD time 1390000), 66 clocks into its run of counted clocks after a reset; breaks N5.

```
                  -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset              .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
flag_in            1   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
flag_out           1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
disagree_counter   0   0   1   2   3   4   5   6   7   0   0   0   0   0   1   2   3
target_clks        8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8   8
```
