# Trace-mined candidates for `pgood_gen` - 2026-12-21 - commit ed9a4c9

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 359 | 353 | 6 | PGOOD_DELAY_CYCLES=5, PGOOD_DELAY_W=3, TARGET=5 |
| shadow | shadow seeds 1-4 | 8012 | 7991 | 21 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r2 | shadow seeds 5-8 | 16010 | 15957 | 53 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r3 | shadow seeds 9-12 | 32011 | 31942 | 69 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r4 | shadow seeds 13-16 | 64014 | 63834 | 180 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r5 | shadow seeds 17-20 | 128015 | 127688 | 327 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r6 | shadow seeds 21-24 | 128010 | 127732 | 278 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r7 | shadow seeds 25-28 | 128011 | 127648 | 363 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |
| shadow_r8 | shadow seeds 29-32 | 128012 | 127717 | 295 | PGOOD_DELAY_CYCLES=4, PGOOD_DELAY_W=3, TARGET=4 |

Capture: the round cap: 8 round(s), the last still adding features. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `pwm_sync` (input, 1 bit), `pgood_comp` (input, 1 bit), `run_active` (input, 1 bit), `PGOOD` (output, 1 bit), `pwm_sync_d` (internal, 1 bit), `pwm_fall` (internal, 1 bit), `qualify_counter` (internal, 3 bit).

| Template | Candidates | Anomalies |
|---|---:|---:|
| past | 1 | 0 |
| implies_and | 1 | 1 |
| next_and | 1 | 0 |
| **total** | 3 | 1 |

Not listed: 1 a cause past max_causes; 4 a contrapositive twin; 4 a response whose consequent recurs within the bound on its own (the antecedent plays no part); 7 a weaker cause of a listed stability rule; 2 a weaker consequent of a listed implication; 2 a weaker startup rule than a listed one; 9 follows from a past relation over an input and the stimulus; 23 implied through another listed implication; 1 the contrapositive of a listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | past | `pwm_sync_d == $past(pwm_sync)` | 630231 | not expressible: the checker has no pwm_sync_d |
| M2 | implies_and | `(pwm_sync && (qualify_counter == 3'd5)) -> PGOOD` | 15 | `(pwm_sync && (dut_qualify_counter == 3'd5)) |-> PGOOD` |
| M3 | next_and | `(pwm_sync && (qualify_counter == 3'd5)) |=> PGOOD` | 15 | `$past(rst_n) && (pwm_sync && (dut_qualify_counter == 3'd5)) |=> PGOOD` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>23 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | range | `qualify_counter <= TARGET` | 630862 | `dut_qualify_counter <= QUAL_CYCLES` | a_qualify_counter_matches_pwm_sync_falls | implied |
| L2 | past | `pwm_fall == $fell(pwm_sync)` | 630231 | `$past(rst_n) |-> (dut_pwm_fall == $fell(pwm_sync))` | a_pwm_fall_is_pwm_sync_falling_edge | implied |
| L3 | implies | `PGOOD -> pgood_comp` | 71678 | `PGOOD |-> pgood_comp` | a_pgood_drops_immediately | implied |
| L4 | implies | `PGOOD -> run_active` | 71678 | `PGOOD |-> run_active` | a_pgood_drops_immediately | implied |
| L5 | implies | `PGOOD -> (qualify_counter == TARGET)` | 71678 | `PGOOD |-> (dut_qualify_counter == QUAL_CYCLES)` | a_pgood_assertion | implied |
| L6 | next | `!pgood_comp |=> (qualify_counter == 3'd0)` | 307722 | `$past(rst_n) && !pgood_comp |=> (dut_qualify_counter == 3'd0)` | a_qualify_counter_resets | implied |
| L7 | next | `!run_active |=> (qualify_counter == 3'd0)` | 312870 | `$past(rst_n) && !run_active |=> (dut_qualify_counter == 3'd0)` | a_qualify_counter_resets | implied |
| L8 | next | `PGOOD |=> (qualify_counter == TARGET)` | 71596 | `$past(rst_n) && PGOOD |=> (dut_qualify_counter == QUAL_CYCLES)` | a_pgood_low_until_timed_qualified, a_qualify_counter_matches_pwm_sync_falls, a_pgood_drops_immediately | implied |
| L9 | holds_until | `!PGOOD, once true, ends only on the clock after pwm_fall` | 559184 | `$past(rst_n) && !PGOOD && !dut_pwm_fall |=> !PGOOD` | a_pgood_low_until_timed_qualified, a_pwm_fall_is_pwm_sync_falling_edge, a_pgood_asserts_when_qualified | implied |
| L10 | holds_until | `!PGOOD, once true, ends only on the clock after pgood_comp` | 559184 | `$past(rst_n) && !PGOOD && !pgood_comp |=> !PGOOD` | a_pgood_low_until_timed_qualified | implied |
| L11 | changes_only_when | `PGOOD changes only on the clock after (qualify_counter >= TARGET - 1)` | 2432 | `$past(rst_n) && !(dut_qualify_counter >= QUAL_CYCLES - 1) |=> $stable(PGOOD)` | a_pgood_low_until_timed_qualified, a_qualify_counter_matches_pwm_sync_falls | implied |
| L12 | changes_only_when | `PGOOD changes only on the clock after run_active` | 2432 | `$past(rst_n) && !run_active |=> $stable(PGOOD)` | a_pgood_drops_immediately, a_pgood_low_until_timed_qualified | implied |
| L13 | changes_only_when | `qualify_counter changes only on the clock after !PGOOD` | 10254 | `$past(rst_n) && PGOOD |=> $stable(dut_qualify_counter)` | a_pgood_low_until_timed_qualified, a_qualify_counter_matches_pwm_sync_falls, a_pgood_drops_immediately | implied |
| L14 | changes_with | `PGOOD changes only on a clock where (qualify_counter == TARGET)` | 2432 | `($past(rst_n) && $changed(PGOOD)) |-> (dut_qualify_counter == QUAL_CYCLES)` | a_pgood_low_until_timed_qualified, a_qualify_counter_matches_pwm_sync_falls, a_pgood_drops_immediately | implied |
| L15 | changes_need_input | `PGOOD changes only within 1 clock of a change of an input` | 2432 | `($past(rst_n) && $past(rst_n, 2) && $changed(PGOOD)) |-> ($changed(pwm_sync) || $changed(pgood_comp) || $changed(run_active) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(pgood_comp, 1) != $past(pgood_comp, 2)) || ($past(run_active, 1) != $past(run_active, 2)))` | a_pgood_asserts_when_qualified, a_pgood_low_until_timed_qualified | implied |
| L16 | changes_need_input | `qualify_counter changes only within 1 clock of a change of an input` | 10254 | `($past(rst_n) && $past(rst_n, 2) && $changed(dut_qualify_counter)) |-> ($changed(pwm_sync) || $changed(pgood_comp) || $changed(run_active) || ($past(pwm_sync, 1) != $past(pwm_sync, 2)) || ($past(pgood_comp, 1) != $past(pgood_comp, 2)) || ($past(run_active, 1) != $past(run_active, 2)))` | a_qualify_counter_matches_pwm_sync_falls | implied |
| L17 | counter_step | `qualify_counter steps only by hold, +1, clear to 0` | 7706 | `$past(rst_n) |-> ((dut_qualify_counter == $past(dut_qualify_counter)) || (dut_qualify_counter == $past(dut_qualify_counter) + 1'b1) || (dut_qualify_counter == '0))` | a_qualify_counter_matches_pwm_sync_falls | implied |
| L18 | counter_bound | `qualify_counter tops out at TARGET: from there it only holds or clears` | 71596 | `($past(rst_n) && ($past(dut_qualify_counter) == QUAL_CYCLES)) |-> ((dut_qualify_counter == QUAL_CYCLES) || (dut_qualify_counter == '0))` | a_qualify_counter_matches_pwm_sync_falls | implied |
| L19 | next_and | `(!PGOOD && (qualify_counter == TARGET)) |=> (qualify_counter == 3'd0)` | 1198 | `$past(rst_n) && (!PGOOD && (dut_qualify_counter == QUAL_CYCLES)) |=> (dut_qualify_counter == 3'd0)` | a_qualify_counter_matches_pwm_sync_falls, a_pgood_asserts_when_qualified | implied |
| L20 | after_reset | `!PGOOD holds on the first 3 clocks after every reset release` | 631 | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3)) |-> !PGOOD` | a_pgood_low_until_timed_qualified | implied |
| L21 | after_reset | `(qualify_counter < TARGET - 2) holds on the first 3 clocks after every reset release` | 631 | `(!$past(rst_n) || !$past(rst_n, 2) || !$past(rst_n, 3)) |-> (dut_qualify_counter < QUAL_CYCLES - 2)` | a_qualify_counter_matches_pwm_sync_falls | implied |
| L22 | after_reset | `(qualify_counter == 3'd0) holds on the first 2 clocks after every reset release` | 631 | `(!$past(rst_n) || !$past(rst_n, 2)) |-> (dut_qualify_counter == 3'd0)` | a_qualify_counter_matches_pwm_sync_falls | implied |
| L23 | cond_step | `(!PGOOD && pwm_fall) |=> qualify_counter == $past(qualify_counter) + 1 or 0` | 43592 | `$past(rst_n) && (!PGOOD && dut_pwm_fall) |=> ((dut_qualify_counter == $past(dut_qualify_counter) + 1'b1) || (dut_qualify_counter == '0))` | a_pwm_fall_is_pwm_sync_falling_edge, a_qualify_counter_matches_pwm_sync_falls, a_pgood_asserts_when_qualified | implied |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `pwm_sync_d` | internal | 1 | M1 | - | a registered copy is restated with $past |

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: changes_only_when `qualify_counter changes only on the clock after !pwm_sync` (10254; broken at shadow clock 123); changes_with `qualify_counter changes only on a clock where !pwm_sync_d` (10254; broken at shadow clock 123); changes_only_when `PGOOD changes only on the clock after !pwm_sync` (2432; broken at shadow clock 203); changes_with `PGOOD changes only on a clock where !pwm_sync` (2432; broken at shadow clock 122)

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | implies_and | `(!pgood_comp && !run_active) -> (qualify_counter == 3'd0)` | 155394 | 3 times | E1, E2, E3 | `(!pgood_comp && !run_active) |-> (dut_qualify_counter == 3'd0)` |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `shadow_r3`, clock 8269 (VCD time 82700000), 55 clocks into its run of counted clocks after a reset; breaks N1.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   0   0   0   0   0   0   0   1   1   1   1   1
pgood_comp        1   1   1   1   1   1   1   1   0   1   1   1   1   1   1   1   1
run_active        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
PGOOD             1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   1   1   1   1   1   0   0   0   0   0   0   0   1   1   1   1
pwm_fall          0   0   0   0   0   1   0   0   0   0   0   0   0   0   0   0   0
qualify_counter   4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
```

**E2** - trace `shadow_r5`, clock 56600 (VCD time 566010000), 413 clocks into its run of counted clocks after a reset; breaks N1.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          0   0   0   0   0   1   1   1   1   1   0   0   0   0   0   0   0
pgood_comp        1   1   1   1   1   1   1   1   0   1   1   1   0   1   1   1   1
run_active        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
PGOOD             1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
pwm_sync_d        0   0   0   0   0   0   1   1   1   1   1   0   0   0   0   0   0
pwm_fall          0   0   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0
qualify_counter   4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
```

**E3** - trace `shadow_r5`, clock 106735 (VCD time 1067360000), 234 clocks into its run of counted clocks after a reset; breaks N1.

```
                 -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset             .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
pwm_sync          1   1   1   1   1   1   1   0   0   0   0   0   0   0   1   1   1
pgood_comp        0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
run_active        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
PGOOD             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
pwm_sync_d        1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   1   1
pwm_fall          0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0   0
qualify_counter   0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
```
