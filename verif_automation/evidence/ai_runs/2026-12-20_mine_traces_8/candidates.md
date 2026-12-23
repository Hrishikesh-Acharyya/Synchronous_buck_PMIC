# Trace-mined candidates for `input_debounce` - 2026-12-20 - commit c37416e

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 132 | 123 | 9 | ASSERT_CLKS=5, RELEASE_CLKS=3, RESET_VALUE=1, CNT_MAX=5, CNT_W=3 |
| shadow | shadow seeds 1-4 | 12010 | 11890 | 120 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |
| shadow_r2 | shadow seeds 5-8 | 24015 | 23814 | 201 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |
| shadow_r3 | shadow seeds 9-12 | 48017 | 47654 | 363 | ASSERT_CLKS=8, RELEASE_CLKS=4, RESET_VALUE=1, CNT_MAX=8, CNT_W=4 |

Capture: saturated: 2 round(s) in a row added no new feature (stopped after round 3). The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8.

Signals: `flag_in` (input, 1 bit), `flag_out` (output, 1 bit), `disagree_counter` (internal, 3 bit), `target_clks` (internal, 3 bit).

State and small registers: `disagree_counter` (small), `target_clks` (small).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 3 | 0 |
| encoding | 1 | 0 |
| implies | 5 | 0 |
| next | 4 | 0 |
| holds_until | 2 | 0 |
| changes_with | 1 | 0 |
| changes_need_input | 3 | 0 |
| pulse_width | 1 | 0 |
| min_gap | 1 | 1 |
| counter_step | 1 | 0 |
| transitions | 1 | 0 |
| **total** | 23 | 1 |

Not listed: 5 a weaker cause of a listed stability rule; 5 a weaker consequent of a listed implication; 4 implied through another listed implication; 5 the contrapositive of a listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `disagree_counter <= 7` | 83481 (distinct 8; numeric bound over traces built with different parameters) | `dut_disagree_counter <= 3'd7` |
| M2 | range | `target_clks <= ASSERT_CLKS` | 83481 (distinct 4) | not expressible: the checker has no target_clks |
| M3 | range | `target_clks >= RELEASE_CLKS` | 83481 (distinct 4) | not expressible: the checker has no target_clks |
| M4 | encoding | `target_clks takes only 3, 4, 5, 8` | 83481 | not expressible: the checker has no target_clks |
| M5 | implies | `(disagree_counter == RELEASE_CLKS) -> !flag_out` | 2075 | `(dut_disagree_counter == RELEASE_CLKS) |-> !flag_out` |
| M6 | implies | `(disagree_counter == 3'd4) -> !flag_out` | 2075 | `(dut_disagree_counter == 3'd4) |-> !flag_out` |
| M7 | implies | `(disagree_counter == 3'd5) -> !flag_out` | 1923 | `(dut_disagree_counter == 3'd5) |-> !flag_out` |
| M8 | implies | `(disagree_counter == 3'd6) -> !flag_out` | 1807 | `(dut_disagree_counter == 3'd6) |-> !flag_out` |
| M9 | implies | `(disagree_counter == 3'd7) -> !flag_out` | 1653 | `(dut_disagree_counter == 3'd7) |-> !flag_out` |
| M10 | next | `(disagree_counter == RELEASE_CLKS) |=> !flag_out` | 2070 | `$past(rst_n) && (dut_disagree_counter == RELEASE_CLKS) |=> !flag_out` |
| M11 | next | `(disagree_counter == 3'd5) |=> !flag_out` | 1920 | `$past(rst_n) && (dut_disagree_counter == 3'd5) |=> !flag_out` |
| M12 | next | `(disagree_counter == 3'd6) |=> !flag_out` | 1800 | `$past(rst_n) && (dut_disagree_counter == 3'd6) |=> !flag_out` |
| M13 | next | `(disagree_counter == 3'd7) |=> (disagree_counter == 3'd0)` | 1643 | `$past(rst_n) && (dut_disagree_counter == 3'd7) |=> (dut_disagree_counter == 3'd0)` |
| M14 | holds_until | `flag_out, once true, ends only on the clock after !flag_in` | 33615 (ends 1678) | `$past(rst_n) && flag_out && flag_in |=> flag_out` |
| M15 | holds_until | `!flag_out, once true, ends only on the clock after flag_in` | 49866 (ends 1522) | `$past(rst_n) && !flag_out && !flag_in |=> !flag_out` |
| M16 | changes_with | `flag_out changes only on a clock where (disagree_counter == 3'd0)` | 3200 | `($past(rst_n) && $changed(flag_out)) |-> (dut_disagree_counter == 3'd0)` |
| M17 | changes_need_input | `flag_out changes only within 8 clocks of a change of an input` | 3057 (delay 8) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past(rst_n, 9) && $changed(flag_out)) |-> ($changed(flag_in) || ($past(flag_in, 1) != $past(flag_in, 2)) || ($past(flag_in, 2) != $past(flag_in, 3)) || ($past(flag_in, 3) != $past(flag_in, 4)) || ($past(flag_in, 4) != $past(flag_in, 5)) || ($past(flag_in, 5) != $past(flag_in, 6)) || ($past(flag_in, 6) != $past(flag_in, 7)) || ($past(flag_in, 7) != $past(flag_in, 8)) || ($past(flag_in, 8) != $past(flag_in, 9)))` |
| M18 | changes_need_input | `disagree_counter changes only within 8 clocks of a change of an input` | 24600 (delay 8) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $past(rst_n, 6) && $past(rst_n, 7) && $past(rst_n, 8) && $past(rst_n, 9) && $changed(dut_disagree_counter)) |-> ($changed(flag_in) || ($past(flag_in, 1) != $past(flag_in, 2)) || ($past(flag_in, 2) != $past(flag_in, 3)) || ($past(flag_in, 3) != $past(flag_in, 4)) || ($past(flag_in, 4) != $past(flag_in, 5)) || ($past(flag_in, 5) != $past(flag_in, 6)) || ($past(flag_in, 6) != $past(flag_in, 7)) || ($past(flag_in, 7) != $past(flag_in, 8)) || ($past(flag_in, 8) != $past(flag_in, 9)))` |
| M19 | changes_need_input | `target_clks changes only within 0 clocks of a change of an input` | 6192 (delay 0) | not expressible: the checker has no target_clks |
| M20 | pulse_width | `flag_out is high at least 3 clocks at a time` | 1799 (pulses 1799) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $fell(flag_out)) |-> ($past(flag_out, 2) && $past(flag_out, 3))` |
| M21 | min_gap | `flag_out stays low at least 5 clocks between pulses` | 1522 (gaps 1522) | `($past(rst_n) && $past(rst_n, 2) && $past(rst_n, 3) && $past(rst_n, 4) && $past(rst_n, 5) && $rose(flag_out)) |-> (!$past(flag_out, 2) && !$past(flag_out, 3) && !$past(flag_out, 4) && !$past(flag_out, 5))` |
| M22 | counter_step | `disagree_counter steps only by hold, +1, clear to 0` | 20692 (steps hold 57789, inc 20692, dec 0, clear 4723) | `$past(rst_n) |-> ((dut_disagree_counter == $past(dut_disagree_counter)) || (dut_disagree_counter == $past(dut_disagree_counter) + 1'b1) || (dut_disagree_counter == '0))` |
| M23 | transitions | `target_clks steps only 3->5, 4->8, 5->3, 8->4` | 6192 (steps 3->5 6, 4->8 3089, 5->3 6, 8->4 3091) | not expressible: the checker has no target_clks |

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
