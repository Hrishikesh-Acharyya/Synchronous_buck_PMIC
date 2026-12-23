# Trace-mined candidates for `spi_slave` - 2026-12-23 - commit bd2f1fe

Candidate invariants: rules no sampled clock of any trace below broke, with enough support. Not facts - a rule a weak stimulus never broke can be a coincidence. Each is for a person (or the mine_traces task) to judge. Anomalies, after the candidates, are near-rules: rules that held with strong support but were broken a few times, with every break shown.

Sampled at every rising edge of `clk`; clocks with `rst_n` at 0 (reset asserted) or any signal at x/z are left out.

| Trace | Kind | Clocks | Counted | In reset | Parameters |
|---|---|---:|---:|---:|---|
| testbench | testbench seeds 1 | 1011399 | 1011189 | 210 | SCK_IDLE_TIMEOUT_CLKS=100 |
| shadow | shadow seeds 1-8 | 480029 | 479957 | 72 | SCK_IDLE_TIMEOUT_CLKS=22 |
| shadow_r2 | shadow seeds 9-16 | 480029 | 479933 | 96 | SCK_IDLE_TIMEOUT_CLKS=22 |
| testbench_s2 | testbench seeds 2 | 316699 | 316694 | 5 | SCK_IDLE_TIMEOUT_CLKS=100 |

Pulses no clock edge sampled - an input or the reset that moved and came back between two rising edges, which every rule here, sampled at the edges, cannot see; a break within 8 clocks after one is marked: `rst_n` to 1 in testbench at 11753070024-11753080024 (before clock 587665).

Capture: the clock cap: 1276757 clocks captured, max_clocks 600000. The trace-quality report (quality.md) says what the traces reached and what they cannot speak about.

Thresholds: min_support 10, min_changes 5, min_distinct 3, max_state_values 8, max_delay 8, max_causes 2, max_density 0.5, near_max_breaks 3, near_max_rate 0.01, near_min_support 50, window 8, reset_window 2, max_anomalies 60, near_per_event 8, max_triples 40.

Signals: `sck` (input, 1 bit), `cs_n` (input, 1 bit), `sdio_in` (input, 1 bit), `sdio_out` (output, 1 bit), `sdio_oe` (output, 1 bit), `addr` (output, 7 bit), `wr_en` (output, 1 bit), `wdata` (output, 8 bit), `rdata` (input, 8 bit), `rd_first` (output, 1 bit), `rd_byte_done` (output, 1 bit), `integrity_ok` (output, 1 bit), `txn_abort` (output, 1 bit), `sck_d` (internal, 1 bit), `cs_n_d` (internal, 1 bit), `sck_rise` (internal, 1 bit), `sck_fall` (internal, 1 bit), `cs_fall` (internal, 1 bit), `cs_rise` (internal, 1 bit), `bit_count` (internal, 3 bit), `byte_count` (internal, 4 bit), `byte_done` (internal, 1 bit), `rx_byte` (internal, 8 bit), `spi_state` (internal, 3 bit), `spi_state_next` (internal, 3 bit), `rw` (internal, 1 bit), `sck_timeout` (internal, 1 bit), `rx_shift` (internal, 7 bit), `crc` (internal, 8 bit), `held_data` (internal, 8 bit), `held_valid` (internal, 1 bit), `tx_shift` (internal, 8 bit), `idle_counter` (internal, 5 to 7 bit).

State registers: `spi_state` (enum), `spi_state_next` (enum).

| Template | Candidates | Anomalies |
|---|---:|---:|
| range | 2 | 0 |
| onehot_group | 20 | 0 |
| le | 1 | 0 |
| past | 7 | 0 |
| implies | 56 | 1 |
| mutex | 13 | 0 |
| next | 75 | 4 |
| eventually | 42 | 0 |
| holds_until | 10 | 0 |
| changes_only_when | 30 | 0 |
| changes_with | 28 | 0 |
| changes_need_input | 18 | 0 |
| pulse_width | 9 | 0 |
| min_gap | 1 | 0 |
| counter_step | 3 | 0 |
| counter_bound | 1 | 0 |
| transitions | 2 | 0 |
| implies_and | 40 | 16 |
| next_and | 40 | 4 |
| cond_const | 5 | 0 |
| cond_eq | 4 | 0 |
| cond_load | 6 | 0 |
| change_follows | 27 | 0 |
| after_reset | 5 | 0 |
| cond_step | 9 | 0 |
| **total** | 454 | 25 |

Not listed: 43 a cause past max_causes; 111 a contrapositive twin; 13 a differential rule that holds on the other kind when tested directly; 74 a mutex inside a listed one-hot group; 13 a next or bounded rule whose consequent is an input; 1 a next-clock near-rule whose same-clock twin shows the same breaks; 33 a response whose consequent recurs within the bound on its own (the antecedent plays no part); 67 a three-signal rule merged into one over a set of values; 53 a three-signal rule past max_triples (implies_and); 12 a three-signal rule past max_triples (next_and); 94 a weaker cause of a listed stability rule; 30 follows from a past relation over an input and the stimulus; 345 implied through another listed implication; 3 over inputs alone (stimulus, not design); 56 the contrapositive of a listed implication.

## Candidates

| Id | Template | Rule | Support | Property in the checker's names |
|---|---|---|---:|---|
| M1 | range | `spi_state_next <= 5` | 2287773 (distinct 6; numeric bound over traces built with different parameters) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M2 | range | `idle_counter <= 100` | 2287773 (distinct 101; numeric bound over traces built with different parameters) | `dut_idle_counter <= 100` |
| M3 | onehot_group | `$onehot0({byte_done, cs_fall, cs_rise, integrity_ok, rd_first, sck_timeout, txn_abort, wr_en})` | 2287773 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no byte_done, sck_timeout |
| M4 | onehot_group | `$onehot0({byte_done, cs_fall, cs_rise, integrity_ok, sck_d, txn_abort})` | 2287773 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no byte_done |
| M5 | onehot_group | `$onehot0({byte_done, cs_fall, cs_rise, integrity_ok, sck_fall, txn_abort})` | 2287773 (restated: sck_fall as ((dut_sck_d & ~(sck))), cs_fall as ((dut_cs_n_d & ~(cs_n))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (sck_fall, cs_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no byte_done |
| M6 | onehot_group | `$onehot0({byte_done, cs_n_d, cs_rise, rd_first, sck_timeout, wr_en})` | 2287773 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no byte_done, sck_timeout |
| M7 | onehot_group | `$onehot0({byte_done, cs_n_d, cs_rise, sck_d})` | 2287773 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no byte_done |
| M8 | onehot_group | `$onehot0({byte_done, cs_n_d, cs_rise, sck_fall})` | 2287773 (restated: sck_fall as ((dut_sck_d & ~(sck))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (sck_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no byte_done |
| M9 | onehot_group | `$onehot0({cs_fall, cs_rise, integrity_ok, rd_byte_done, rd_first, sck_timeout, txn_abort, wr_en})` | 2287773 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no sck_timeout |
| M10 | onehot_group | `$onehot0({cs_fall, cs_rise, integrity_ok, rd_byte_done, sck_d, txn_abort})` | 2287773 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | `$onehot0({((dut_cs_n_d & ~(cs_n))), ((~(dut_cs_n_d) & cs_n)), integrity_ok, rd_byte_done, dut_sck_d, txn_abort})` |
| M11 | onehot_group | `$onehot0({cs_fall, cs_rise, integrity_ok, rd_byte_done, sck_fall, txn_abort})` | 2287773 (restated: sck_fall as ((dut_sck_d & ~(sck))), cs_fall as ((dut_cs_n_d & ~(cs_n))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (sck_fall, cs_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | `$onehot0({((dut_cs_n_d & ~(cs_n))), ((~(dut_cs_n_d) & cs_n)), integrity_ok, rd_byte_done, ((dut_sck_d & ~(sck))), txn_abort})` |
| M12 | onehot_group | `$onehot0({cs_fall, integrity_ok, rd_first, sdio_oe, txn_abort, wr_en})` | 2287773 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | `$onehot0({((dut_cs_n_d & ~(cs_n))), integrity_ok, rd_first, sdio_oe, txn_abort, wr_en})` |
| M13 | onehot_group | `$onehot0({cs_n_d, cs_rise, rd_byte_done, rd_first, sck_timeout, wr_en})` | 2287773 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no sck_timeout |
| M14 | onehot_group | `$onehot0({cs_n_d, cs_rise, rd_byte_done, sck_d})` | 2287773 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `$onehot0({dut_cs_n_d, ((~(dut_cs_n_d) & cs_n)), rd_byte_done, dut_sck_d})` |
| M15 | onehot_group | `$onehot0({cs_n_d, cs_rise, rd_byte_done, sck_fall})` | 2287773 (restated: sck_fall as ((dut_sck_d & ~(sck))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (sck_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | `$onehot0({dut_cs_n_d, ((~(dut_cs_n_d) & cs_n)), rd_byte_done, ((dut_sck_d & ~(sck)))})` |
| M16 | onehot_group | `$onehot0({cs_n_d, rd_first, sdio_oe, wr_en})` | 2287773 | `$onehot0({dut_cs_n_d, rd_first, sdio_oe, wr_en})` |
| M17 | onehot_group | `$onehot0({cs_rise, integrity_ok, rd_first, sck_rise, txn_abort, wr_en})` | 2287773 (restated: sck_rise as ((~(dut_sck_d) & sck)), cs_rise as ((~(dut_cs_n_d) & cs_n)) (sck_rise, cs_rise defined by its RTL expression, confirmed on every trace)) | `$onehot0({((~(dut_cs_n_d) & cs_n)), integrity_ok, rd_first, ((~(dut_sck_d) & sck)), txn_abort, wr_en})` |
| M18 | onehot_group | `$onehot0({cs_rise, integrity_ok, sck_d, sck_rise, txn_abort})` | 2287773 (restated: sck_rise as ((~(dut_sck_d) & sck)), cs_rise as ((~(dut_cs_n_d) & cs_n)) (sck_rise, cs_rise defined by its RTL expression, confirmed on every trace)) | `$onehot0({((~(dut_cs_n_d) & cs_n)), integrity_ok, dut_sck_d, ((~(dut_sck_d) & sck)), txn_abort})` |
| M19 | onehot_group | `$onehot0({cs_rise, integrity_ok, sck_fall, sck_rise, txn_abort})` | 2287773 (restated: sck_rise as ((~(dut_sck_d) & sck)), sck_fall as ((dut_sck_d & ~(sck))), cs_rise as ((~(dut_cs_n_d) & cs_n)) (sck_rise, sck_fall, cs_rise defined by its RTL expression, confirmed on every trace)) | `$onehot0({((~(dut_cs_n_d) & cs_n)), integrity_ok, ((dut_sck_d & ~(sck))), ((~(dut_sck_d) & sck)), txn_abort})` |
| M20 | onehot_group | `$onehot0({held_valid, rd_byte_done, rd_first})` | 2287773 | not expressible: the checker has no held_valid |
| M21 | onehot_group | `$onehot0({held_valid, rd_first, sdio_oe})` | 2287773 | not expressible: the checker has no held_valid |
| M22 | onehot_group | `$onehot0({integrity_ok, rw, txn_abort, wr_en})` | 2287773 | not expressible: the checker has no rw |
| M23 | le | `rx_shift <= rx_byte` | 2287773 (strict 1389127) | not expressible: the checker has no rx_byte, rx_shift |
| M24 | past | `sck_d == $past(sck)` | 2287675 | `$past(rst_n) |-> (dut_sck_d == $past(sck))` |
| M25 | past | `cs_n_d == $past(cs_n)` | 2287675 | `$past(rst_n) |-> (dut_cs_n_d == $past(cs_n))` |
| M26 | past | `sck_rise == $rose(sck)` | 2287675 | not expressible: the checker has no sck_rise |
| M27 | past | `sck_fall == $fell(sck)` | 2287675 | not expressible: the checker has no sck_fall |
| M28 | past | `cs_fall == $fell(cs_n)` | 2287675 | not expressible: the checker has no cs_fall |
| M29 | past | `cs_rise == $rose(cs_n)` | 2287675 | not expressible: the checker has no cs_rise |
| M30 | past | `spi_state == $past(spi_state_next)` | 2287675 | not expressible: the checker has no spi_state_next |
| M31 | implies | `cs_n -> (spi_state_next == 3'd0)` | 99317 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M32 | implies | `sdio_oe -> (spi_state == 3'd4)` | 953728 | `sdio_oe |-> (dut_spi_state == 3'd4)` |
| M33 | implies | `sdio_oe -> rw` | 953728 | not expressible: the checker has no rw |
| M34 | implies | `wr_en -> sck_d` | 5286 | `wr_en |-> dut_sck_d` |
| M35 | implies | `wr_en -> (bit_count == 3'd0)` | 5286 | not expressible: the checker has no bit_count |
| M36 | implies | `wr_en -> (spi_state == 3'd2)` | 5286 | `wr_en |-> (dut_spi_state == 3'd2)` |
| M37 | implies | `wr_en -> (spi_state_next == 3'd2)` | 5286 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M38 | implies | `wr_en -> held_valid` | 5286 | not expressible: the checker has no held_valid |
| M39 | implies | `rd_first -> sck_fall` | 1634 (restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | `rd_first |-> ((dut_sck_d & ~(sck)))` |
| M40 | implies | `rd_first -> (bit_count == 3'd7)` | 1634 | not expressible: the checker has no bit_count |
| M41 | implies | `rd_first -> (spi_state_next == 3'd3)` | 1634 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M42 | implies | `rd_byte_done -> sdio_oe` | 5064 | `rd_byte_done |-> sdio_oe` |
| M43 | implies | `rd_byte_done -> byte_done` | 5064 | not expressible: the checker has no byte_done |
| M44 | implies | `rd_byte_done -> (spi_state == 3'd4)` | 5064 | `rd_byte_done |-> (dut_spi_state == 3'd4)` |
| M45 | implies | `rd_byte_done -> (spi_state_next == 3'd4)` | 5064 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M46 | implies | `integrity_ok -> cs_n` | 1466 | `integrity_ok |-> cs_n` |
| M47 | implies | `integrity_ok -> cs_n_d` | 1466 | `integrity_ok |-> dut_cs_n_d` |
| M48 | implies | `integrity_ok -> (bit_count == 3'd0)` | 1466 | not expressible: the checker has no bit_count |
| M49 | implies | `integrity_ok -> (spi_state == 3'd0)` | 1466 | `integrity_ok |-> (dut_spi_state == 3'd0)` |
| M50 | implies | `integrity_ok -> (spi_state_next == 3'd0)` | 1466 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M51 | implies | `integrity_ok -> held_valid` | 1466 | not expressible: the checker has no held_valid |
| M52 | implies | `txn_abort -> cs_n` | 1032 | `txn_abort |-> cs_n` |
| M53 | implies | `txn_abort -> cs_n_d` | 1032 | `txn_abort |-> dut_cs_n_d` |
| M54 | implies | `txn_abort -> (spi_state == 3'd0)` | 1032 | `txn_abort |-> (dut_spi_state == 3'd0)` |
| M55 | implies | `txn_abort -> (spi_state_next == 3'd0)` | 1032 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M56 | implies | `cs_n_d -> (spi_state == 3'd0)` | 99372 | `dut_cs_n_d |-> (dut_spi_state == 3'd0)` |
| M57 | implies | `cs_fall -> (spi_state == 3'd0)` | 4209 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | `((dut_cs_n_d & ~(cs_n))) |-> (dut_spi_state == 3'd0)` |
| M58 | implies | `cs_fall -> (spi_state_next == 3'd1)` | 4209 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))), spi_state_next as dut_spi_state one clock later (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M59 | implies | `cs_rise -> (spi_state_next == 3'd0)` | 4154 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)), spi_state_next as dut_spi_state one clock later (cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M60 | implies | `byte_done -> sck_rise` | 18318 (restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no byte_done |
| M61 | implies | `byte_done -> (bit_count == 3'd7)` | 18318 | not expressible: the checker has no bit_count, byte_done |
| M62 | implies | `(spi_state == 3'd0) -> !sck_d` | 99372 | `(dut_spi_state == 3'd0) |-> !dut_sck_d` |
| M63 | implies | `(spi_state == 3'd0) -> cs_n_d` | 99372 | `(dut_spi_state == 3'd0) |-> dut_cs_n_d` |
| M64 | implies | `(spi_state == 3'd0) -> !cs_rise` | 99372 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `(dut_spi_state == 3'd0) |-> !((~(dut_cs_n_d) & cs_n))` |
| M65 | implies | `(spi_state == 3'd0) -> !byte_done` | 99372 | not expressible: the checker has no byte_done |
| M66 | implies | `(spi_state == 3'd0) -> !sck_timeout` | 99372 | not expressible: the checker has no sck_timeout |
| M67 | implies | `(spi_state == 3'd1) -> !rw` | 365980 | not expressible: the checker has no rw |
| M68 | implies | `(spi_state == 3'd1) -> !held_valid` | 365980 | not expressible: the checker has no held_valid |
| M69 | implies | `(spi_state == 3'd2) -> !rw` | 655081 | not expressible: the checker has no rw |
| M70 | implies | `(spi_state == 3'd3) -> rw` | 194986 | not expressible: the checker has no rw |
| M71 | implies | `(spi_state == 3'd4) -> sdio_oe` | 953728 | `(dut_spi_state == 3'd4) |-> sdio_oe` |
| M72 | implies | `(spi_state == 3'd4) -> rw` | 953728 | not expressible: the checker has no rw |
| M73 | implies | `(spi_state_next == 3'd0) -> !sck` | 99317 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M74 | implies | `(spi_state_next == 3'd0) -> cs_n` | 99317 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M75 | implies | `(spi_state_next == 3'd0) -> !sck_d` | 99317 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M76 | implies | `(spi_state_next == 3'd1) -> !sdio_oe` | 365992 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M77 | implies | `(spi_state_next == 3'd1) -> !byte_done` | 365992 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M78 | implies | `(spi_state_next == 3'd2) -> !cs_n_d` | 655108 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M79 | implies | `(spi_state_next == 3'd2) -> !rw` | 655108 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M80 | implies | `(spi_state_next == 3'd3) -> !sdio_oe` | 194990 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M81 | implies | `(spi_state_next == 3'd3) -> !cs_n_d` | 194990 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M82 | implies | `(spi_state_next == 3'd3) -> !held_valid` | 194990 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M83 | implies | `(spi_state_next == 3'd4) -> !cs_n_d` | 953740 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M84 | implies | `(spi_state_next == 3'd4) -> rw` | 953740 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M85 | implies | `(spi_state_next == 3'd5) -> !cs_n_d` | 18626 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M86 | implies | `sck_timeout -> (spi_state_next == 3'd5)` | 136 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M87 | mutex | `never rd_first and sck together` | 1634 | `!(rd_first && sck)` |
| M88 | mutex | `never integrity_ok and sck together` | 1466 | `!(integrity_ok && sck)` |
| M89 | mutex | `never sck and txn_abort together` | 1032 | `!(sck && txn_abort)` |
| M90 | mutex | `never cs_rise and sck together` | 4154 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `!(((~(dut_cs_n_d) & cs_n)) && sck)` |
| M91 | mutex | `never cs_n and wr_en together` | 5286 | `!(cs_n && wr_en)` |
| M92 | mutex | `never cs_n and rd_first together` | 1634 | `!(cs_n && rd_first)` |
| M93 | mutex | `never cs_n and rd_byte_done together` | 5064 | `!(cs_n && rd_byte_done)` |
| M94 | mutex | `never cs_n and sck_d together` | 99317 | `!(cs_n && dut_sck_d)` |
| M95 | mutex | `never cs_n and sck_rise together` | 99317 (restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | `!(cs_n && ((~(dut_sck_d) & sck)))` |
| M96 | mutex | `never cs_n and sck_fall together` | 99317 (restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | `!(cs_n && ((dut_sck_d & ~(sck))))` |
| M97 | mutex | `never byte_done and cs_n together` | 18318 | not expressible: the checker has no byte_done |
| M98 | mutex | `never cs_n and sck_timeout together` | 136 | not expressible: the checker has no sck_timeout |
| M99 | mutex | `never held_valid and rw together` | 537726 | not expressible: the checker has no held_valid, rw |
| M100 | next | `cs_n |=> (spi_state == 3'd0)` | 99274 | `$past(rst_n) && cs_n |=> (dut_spi_state == 3'd0)` |
| M101 | next | `sdio_oe |=> !rd_first` | 953717 | `$past(rst_n) && sdio_oe |=> !rd_first` |
| M102 | next | `sdio_oe |=> rw` | 953717 | not expressible: the checker has no rw |
| M103 | next | `!sdio_oe |=> !rd_byte_done` | 1333958 | `$past(rst_n) && !sdio_oe |=> !rd_byte_done` |
| M104 | next | `wr_en |=> (bit_count == 3'd0)` | 5285 | not expressible: the checker has no bit_count |
| M105 | next | `wr_en |=> !sck_timeout` | 5285 | not expressible: the checker has no sck_timeout |
| M106 | next | `wr_en |=> held_valid` | 5285 | not expressible: the checker has no held_valid |
| M107 | next | `rd_first |=> (bit_count == 3'd7)` | 1634 | not expressible: the checker has no bit_count |
| M108 | next | `rd_byte_done |=> (spi_state_next == 3'd4)` | 5064 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M109 | next | `integrity_ok |=> (bit_count == 3'd0)` | 1466 | not expressible: the checker has no bit_count |
| M110 | next | `integrity_ok |=> held_valid` | 1466 | not expressible: the checker has no held_valid |
| M111 | next | `txn_abort |=> !rw` | 1032 | not expressible: the checker has no rw |
| M112 | next | `cs_n_d |=> !sdio_oe` | 99330 | `$past(rst_n) && dut_cs_n_d |=> !sdio_oe` |
| M113 | next | `cs_n_d |=> !rd_first` | 99330 | `$past(rst_n) && dut_cs_n_d |=> !rd_first` |
| M114 | next | `cs_n_d |=> !byte_done` | 99330 | not expressible: the checker has no byte_done |
| M115 | next | `cs_n_d |=> !sck_timeout` | 99330 | not expressible: the checker has no sck_timeout |
| M116 | next | `sck_rise |=> !sck_timeout` | 147926 (restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no sck_timeout |
| M117 | next | `sck_fall |=> !sck_timeout` | 147898 (restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no sck_timeout |
| M118 | next | `cs_fall |=> (bit_count == 3'd0)` | 4209 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no bit_count |
| M119 | next | `cs_fall |=> (spi_state_next == 3'd1)` | 4209 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))), spi_state_next as dut_spi_state one clock later (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M120 | next | `cs_rise |=> (spi_state_next == 3'd0)` | 4153 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)), spi_state_next as dut_spi_state one clock later (cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M121 | next | `!cs_rise |=> !integrity_ok` | 2283522 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !((~(dut_cs_n_d) & cs_n)) |=> !integrity_ok` |
| M122 | next | `!cs_rise |=> !txn_abort` | 2283522 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !((~(dut_cs_n_d) & cs_n)) |=> !txn_abort` |
| M123 | next | `(bit_count == 3'd0) |=> !rd_first` | 398719 | not expressible: the checker has no bit_count |
| M124 | next | `(bit_count == 3'd0) |=> !byte_done` | 398719 | not expressible: the checker has no bit_count, byte_done |
| M125 | next | `(bit_count == 3'd1) |=> !rd_first` | 272971 | not expressible: the checker has no bit_count |
| M126 | next | `(bit_count == 3'd1) |=> !integrity_ok` | 272971 | not expressible: the checker has no bit_count |
| M127 | next | `(bit_count == 3'd1) |=> !byte_done` | 272971 | not expressible: the checker has no bit_count, byte_done |
| M128 | next | `(bit_count == 3'd2) |=> !rd_first` | 269897 | not expressible: the checker has no bit_count |
| M129 | next | `(bit_count == 3'd2) |=> !integrity_ok` | 269897 | not expressible: the checker has no bit_count |
| M130 | next | `(bit_count == 3'd2) |=> !byte_done` | 269897 | not expressible: the checker has no bit_count, byte_done |
| M131 | next | `(bit_count == 3'd3) |=> !rd_first` | 269508 | not expressible: the checker has no bit_count |
| M132 | next | `(bit_count == 3'd3) |=> !integrity_ok` | 269508 | not expressible: the checker has no bit_count |
| M133 | next | `(bit_count == 3'd3) |=> !byte_done` | 269508 | not expressible: the checker has no bit_count, byte_done |
| M134 | next | `(bit_count == 3'd4) |=> !rd_first` | 269186 | not expressible: the checker has no bit_count |
| M135 | next | `(bit_count == 3'd4) |=> !integrity_ok` | 269186 | not expressible: the checker has no bit_count |
| M136 | next | `(bit_count == 3'd4) |=> !byte_done` | 269186 | not expressible: the checker has no bit_count, byte_done |
| M137 | next | `(bit_count == 3'd5) |=> !rd_first` | 268687 | not expressible: the checker has no bit_count |
| M138 | next | `(bit_count == 3'd5) |=> !integrity_ok` | 268687 | not expressible: the checker has no bit_count |
| M139 | next | `(bit_count == 3'd5) |=> !byte_done` | 268687 | not expressible: the checker has no bit_count, byte_done |
| M140 | next | `(bit_count == 3'd6) |=> !integrity_ok` | 268469 | not expressible: the checker has no bit_count |
| M141 | next | `(bit_count == 3'd6) |=> !byte_done` | 268469 | not expressible: the checker has no bit_count, byte_done |
| M142 | next | `(bit_count == 3'd7) |=> !integrity_ok` | 270238 | not expressible: the checker has no bit_count |
| M143 | next | `byte_done |=> (bit_count == 3'd0)` | 18316 | not expressible: the checker has no bit_count, byte_done |
| M144 | next | `!byte_done |=> !wr_en` | 2269359 | not expressible: the checker has no byte_done |
| M145 | next | `(spi_state == 3'd0) |=> !sdio_oe` | 99330 | `$past(rst_n) && (dut_spi_state == 3'd0) |=> !sdio_oe` |
| M146 | next | `(spi_state == 3'd0) |=> !rd_first` | 99330 | `$past(rst_n) && (dut_spi_state == 3'd0) |=> !rd_first` |
| M147 | next | `(spi_state == 3'd0) |=> !cs_rise` | 99330 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (dut_spi_state == 3'd0) |=> !((~(dut_cs_n_d) & cs_n))` |
| M148 | next | `(spi_state == 3'd0) |=> !byte_done` | 99330 | not expressible: the checker has no byte_done |
| M149 | next | `(spi_state == 3'd0) |=> !sck_timeout` | 99330 | not expressible: the checker has no sck_timeout |
| M150 | next | `(spi_state == 3'd1) |=> !held_valid` | 365968 | not expressible: the checker has no held_valid |
| M151 | next | `(spi_state == 3'd2) |=> !rw` | 655053 | not expressible: the checker has no rw |
| M152 | next | `(spi_state == 3'd3) |=> rw` | 194981 | not expressible: the checker has no rw |
| M153 | next | `(spi_state == 3'd4) |=> !rd_first` | 953717 | `$past(rst_n) && (dut_spi_state == 3'd4) |=> !rd_first` |
| M154 | next | `(spi_state == 3'd4) |=> rw` | 953717 | not expressible: the checker has no rw |
| M155 | next | `(spi_state == 3'd5) |=> !sdio_oe` | 18626 | `$past(rst_n) && (dut_spi_state == 3'd5) |=> !sdio_oe` |
| M156 | next | `(spi_state == 3'd5) |=> !wr_en` | 18626 | `$past(rst_n) && (dut_spi_state == 3'd5) |=> !wr_en` |
| M157 | next | `(spi_state == 3'd5) |=> !rd_first` | 18626 | `$past(rst_n) && (dut_spi_state == 3'd5) |=> !rd_first` |
| M158 | next | `(spi_state == 3'd5) |=> !integrity_ok` | 18626 | `$past(rst_n) && (dut_spi_state == 3'd5) |=> !integrity_ok` |
| M159 | next | `(spi_state_next == 3'd0) |=> cs_n_d` | 99274 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M160 | next | `(spi_state_next == 3'd0) |=> (spi_state == 3'd0)` | 99274 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M161 | next | `(spi_state_next == 3'd1) |=> (spi_state == 3'd1)` | 365980 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M162 | next | `(spi_state_next == 3'd2) |=> (spi_state == 3'd2)` | 655081 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M163 | next | `(spi_state_next == 3'd3) |=> (spi_state == 3'd3)` | 194986 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M164 | next | `(spi_state_next == 3'd4) |=> sdio_oe` | 953728 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M165 | next | `(spi_state_next == 3'd4) |=> (spi_state == 3'd4)` | 953728 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M166 | next | `(spi_state_next == 3'd5) |=> (spi_state == 3'd5)` | 18626 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M167 | next | `rw |=> !txn_abort` | 1193745 | not expressible: the checker has no rw |
| M168 | next | `rw |=> !held_valid` | 1193745 | not expressible: the checker has no held_valid, rw |
| M169 | next | `!rw |=> !sdio_oe` | 1093930 | not expressible: the checker has no rw |
| M170 | next | `!rw |=> !rd_first` | 1093930 | not expressible: the checker has no rw |
| M171 | next | `sck_timeout |=> (spi_state_next == 3'd5)` | 136 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M172 | next | `held_valid |=> !rw` | 537699 | not expressible: the checker has no held_valid, rw |
| M173 | next | `!held_valid |=> !wr_en` | 1749976 | not expressible: the checker has no held_valid |
| M174 | next | `!held_valid |=> !integrity_ok` | 1749976 | not expressible: the checker has no held_valid |
| M175 | eventually | `sdio_oe is followed by (spi_state == 3'd0) within the run (longest wait 6850)` | 952158 (delay 6850; open 0) | not expressible as drafted: the longest wait (6850 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M176 | eventually | `sdio_oe is followed by (spi_state_next == 3'd0) within the run (longest wait 6849)` | 952158 (delay 6849; open 0) | not expressible as drafted: the longest wait (6849 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M177 | eventually | `rd_first is followed by rd_byte_done within the run (longest wait 2579)` | 1619 (delay 2579; open 0) | not expressible as drafted: the longest wait (2579 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M178 | eventually | `rd_first is followed by byte_done within the run (longest wait 135)` | 1634 (delay 135; open 0) | not expressible as drafted: the longest wait (135 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M179 | eventually | `rd_first is followed by (spi_state == 3'd0) within the run (longest wait 6876)` | 1622 (delay 6876; open 0) | not expressible as drafted: the longest wait (6876 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M180 | eventually | `rd_first is followed by (spi_state_next == 3'd0) within the run (longest wait 6875)` | 1622 (delay 6875; open 0) | not expressible as drafted: the longest wait (6875 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M181 | eventually | `rd_byte_done is followed by (spi_state == 3'd0) within the run (longest wait 6451)` | 5046 (delay 6451; open 0) | not expressible as drafted: the longest wait (6451 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M182 | eventually | `rd_byte_done is followed by (spi_state_next == 3'd0) within the run (longest wait 6450)` | 5046 (delay 6450; open 0) | not expressible as drafted: the longest wait (6450 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M183 | eventually | `txn_abort is followed by wr_en within the run (longest wait 23268)` | 751 (delay 23268; open 0) | not expressible as drafted: the longest wait (23268 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M184 | eventually | `txn_abort is followed by rd_first within the run (longest wait 31197)` | 1004 (delay 31197; open 0) | not expressible as drafted: the longest wait (31197 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M185 | eventually | `txn_abort is followed by rd_byte_done within the run (longest wait 31622)` | 1000 (delay 31622; open 0) | not expressible as drafted: the longest wait (31622 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M186 | eventually | `txn_abort is followed by byte_done within the run (longest wait 13349)` | 1028 (delay 13349; open 0) | not expressible as drafted: the longest wait (13349 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M187 | eventually | `txn_abort is followed by (spi_state == 3'd3) within the run (longest wait 30823)` | 1006 (delay 30823; open 0) | not expressible as drafted: the longest wait (30823 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M188 | eventually | `txn_abort is followed by (spi_state_next == 3'd3) within the run (longest wait 30822)` | 1006 (delay 30822; open 0) | not expressible as drafted: the longest wait (30822 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M189 | eventually | `(spi_state == 3'd3) is followed by rd_byte_done within the run (longest wait 2660)` | 193922 (delay 2660; open 0) | not expressible as drafted: the longest wait (2660 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M190 | eventually | `(spi_state == 3'd3) is followed by byte_done within the run (longest wait 1200)` | 194885 (delay 1200; open 0) | not expressible as drafted: the longest wait (1200 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M191 | eventually | `(spi_state == 3'd3) is followed by (spi_state_next == 3'd0) within the run (longest wait 7249)` | 194058 (delay 7249; open 0) | not expressible as drafted: the longest wait (7249 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M192 | eventually | `(spi_state == 3'd4) is followed by (spi_state_next == 3'd0) within the run (longest wait 6849)` | 952158 (delay 6849; open 0) | not expressible as drafted: the longest wait (6849 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M193 | eventually | `(spi_state == 3'd5) is followed by wr_en within the run (longest wait 20358)` | 18476 (delay 20358; open 0) | not expressible as drafted: the longest wait (20358 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M194 | eventually | `(spi_state == 3'd5) is followed by rd_first within the run (longest wait 4297)` | 17564 (delay 4297; open 0) | not expressible as drafted: the longest wait (4297 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M195 | eventually | `(spi_state == 3'd5) is followed by rd_byte_done within the run (longest wait 4722)` | 17564 (delay 4722; open 0) | not expressible as drafted: the longest wait (4722 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M196 | eventually | `(spi_state == 3'd5) is followed by byte_done within the run (longest wait 1200)` | 18626 (delay 1200; open 0) | not expressible as drafted: the longest wait (1200 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M197 | eventually | `(spi_state == 3'd5) is followed by (spi_state_next == 3'd0) within the run (longest wait 3472)` | 18626 (delay 3472; open 0) | not expressible as drafted: the longest wait (3472 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M198 | eventually | `(spi_state == 3'd5) is followed by (spi_state_next == 3'd3) within the run (longest wait 3922)` | 17856 (delay 3922; open 0) | not expressible as drafted: the longest wait (3922 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M199 | eventually | `(spi_state_next == 3'd3) is followed by rd_byte_done within the run (longest wait 2661)` | 193922 (delay 2661; open 0) | not expressible as drafted: the longest wait (2661 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M200 | eventually | `(spi_state_next == 3'd3) is followed by byte_done within the run (longest wait 1200)` | 194890 (delay 1200; open 0) | not expressible as drafted: the longest wait (1200 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M201 | eventually | `(spi_state_next == 3'd3) is followed by (spi_state == 3'd0) within the run (longest wait 7251)` | 194058 (delay 7251; open 0) | not expressible as drafted: the longest wait (7251 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M202 | eventually | `(spi_state_next == 3'd4) is followed by (spi_state == 3'd0) within the run (longest wait 6851)` | 952158 (delay 6851; open 0) | not expressible as drafted: the longest wait (6851 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M203 | eventually | `(spi_state_next == 3'd5) is followed by wr_en within the run (longest wait 20359)` | 18476 (delay 20359; open 0) | not expressible as drafted: the longest wait (20359 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M204 | eventually | `(spi_state_next == 3'd5) is followed by rd_first within the run (longest wait 4298)` | 17564 (delay 4298; open 0) | not expressible as drafted: the longest wait (4298 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M205 | eventually | `(spi_state_next == 3'd5) is followed by rd_byte_done within the run (longest wait 4723)` | 17564 (delay 4723; open 0) | not expressible as drafted: the longest wait (4723 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M206 | eventually | `(spi_state_next == 3'd5) is followed by byte_done within the run (longest wait 1200)` | 18626 (delay 1200; open 0) | not expressible as drafted: the longest wait (1200 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M207 | eventually | `(spi_state_next == 3'd5) is followed by (spi_state == 3'd0) within the run (longest wait 3474)` | 18626 (delay 3474; open 0) | not expressible as drafted: the longest wait (3474 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M208 | eventually | `(spi_state_next == 3'd5) is followed by (spi_state == 3'd3) within the run (longest wait 3924)` | 17856 (delay 3924; open 0) | not expressible as drafted: the longest wait (3924 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M209 | eventually | `sck_timeout is followed by wr_en within the run (longest wait 20359)` | 134 (delay 20359; open 0) | not expressible as drafted: the longest wait (20359 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M210 | eventually | `sck_timeout is followed by rd_first within the run (longest wait 4298)` | 131 (delay 4298; open 0) | not expressible as drafted: the longest wait (4298 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M211 | eventually | `sck_timeout is followed by rd_byte_done within the run (longest wait 4723)` | 131 (delay 4723; open 0) | not expressible as drafted: the longest wait (4723 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M212 | eventually | `sck_timeout is followed by byte_done within the run (longest wait 923)` | 136 (delay 923; open 0) | not expressible as drafted: the longest wait (923 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M213 | eventually | `sck_timeout is followed by (spi_state == 3'd0) within the run (longest wait 3474)` | 136 (delay 3474; open 0) | not expressible as drafted: the longest wait (3474 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M214 | eventually | `sck_timeout is followed by (spi_state == 3'd3) within the run (longest wait 3924)` | 132 (delay 3924; open 0) | not expressible as drafted: the longest wait (3924 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M215 | eventually | `sck_timeout is followed by (spi_state_next == 3'd0) within the run (longest wait 3473)` | 136 (delay 3473; open 0) | not expressible as drafted: the longest wait (3473 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M216 | eventually | `sck_timeout is followed by (spi_state_next == 3'd3) within the run (longest wait 3923)` | 132 (delay 3923; open 0) | not expressible as drafted: the longest wait (3923 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually |
| M217 | holds_until | `!sdio_oe, once true, ends only on the clock after byte_done` | 1334045 (ends 1624) | not expressible: the checker has no byte_done |
| M218 | holds_until | `!sdio_oe, once true, ends only on the clock after (spi_state == 3'd3)` | 1334045 (ends 1624) | `$past(rst_n) && !sdio_oe && !(dut_spi_state == 3'd3) |=> !sdio_oe` |
| M219 | holds_until | `rw, once true, ends only on the clock after cs_fall` | 1193798 (ends 1618; restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no rw |
| M220 | holds_until | `rw, once true, ends only on the clock after !sck` | 1193798 (ends 1618) | not expressible: the checker has no rw |
| M221 | holds_until | `!rw, once true, ends only on the clock after byte_done` | 1093975 (ends 1671) | not expressible: the checker has no byte_done, rw |
| M222 | holds_until | `!rw, once true, ends only on the clock after (spi_state_next == 3'd3)` | 1093975 (ends 1671; restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M223 | holds_until | `held_valid, once true, ends only on the clock after cs_fall` | 537726 (ends 2117; restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no held_valid |
| M224 | holds_until | `held_valid, once true, ends only on the clock after !sck` | 537726 (ends 2117) | not expressible: the checker has no held_valid |
| M225 | holds_until | `!held_valid, once true, ends only on the clock after byte_done` | 1750047 (ends 2144) | not expressible: the checker has no byte_done, held_valid |
| M226 | holds_until | `!held_valid, once true, ends only on the clock after (spi_state == 3'd2)` | 1750047 (ends 2144) | not expressible: the checker has no held_valid |
| M227 | changes_only_when | `sdio_out changes only on the clock after sck_fall` | 14227 (restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && !((dut_sck_d & ~(sck))) |=> $stable(sdio_out)` |
| M228 | changes_only_when | `sdio_out changes only on the clock after rw` | 14227 | not expressible: the checker has no rw |
| M229 | changes_only_when | `sdio_oe changes only on the clock after rw` | 3237 | not expressible: the checker has no rw |
| M230 | changes_only_when | `wr_en changes only on the clock after held_valid` | 10571 | not expressible: the checker has no held_valid |
| M231 | changes_only_when | `wr_en changes only on the clock after (spi_state == 3'd2)` | 10571 | `$past(rst_n) && !(dut_spi_state == 3'd2) |=> $stable(wr_en)` |
| M232 | changes_only_when | `wdata changes only on the clock after byte_done` | 5219 | not expressible: the checker has no byte_done, wdata |
| M233 | changes_only_when | `wdata changes only on the clock after held_valid` | 5219 | not expressible: the checker has no held_valid, wdata |
| M234 | changes_only_when | `rd_first changes only on the clock after (spi_state == 3'd3)` | 3268 | `$past(rst_n) && !(dut_spi_state == 3'd3) |=> $stable(rd_first)` |
| M235 | changes_only_when | `rd_first changes only on the clock after (spi_state_next == 3'd3)` | 3268 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M236 | changes_only_when | `rd_byte_done changes only on the clock after (bit_count == 3'd7)` | 10128 | not expressible: the checker has no bit_count |
| M237 | changes_only_when | `rd_byte_done changes only on the clock after sdio_oe` | 10128 | `$past(rst_n) && !sdio_oe |=> $stable(rd_byte_done)` |
| M238 | changes_only_when | `integrity_ok changes only on the clock after cs_n` | 2932 | `$past(rst_n) && !cs_n |=> $stable(integrity_ok)` |
| M239 | changes_only_when | `integrity_ok changes only on the clock after (bit_count == 3'd0)` | 2932 | not expressible: the checker has no bit_count |
| M240 | changes_only_when | `txn_abort changes only on the clock after cs_n` | 2064 | `$past(rst_n) && !cs_n |=> $stable(txn_abort)` |
| M241 | changes_only_when | `txn_abort changes only on the clock after !rw` | 2064 | not expressible: the checker has no rw |
| M242 | changes_only_when | `cs_n_d changes only on the clock after !sck_d` | 8362 | `$past(rst_n) && dut_sck_d |=> $stable(dut_cs_n_d)` |
| M243 | changes_only_when | `cs_rise changes only on the clock after !sck` | 8307 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && sck |=> $stable(((~(dut_cs_n_d) & cs_n)))` |
| M244 | changes_only_when | `bit_count changes only on the clock after !sck_d` | 148217 | not expressible: the checker has no bit_count |
| M245 | changes_only_when | `byte_count changes only on the clock after !sck_d` | 21899 | not expressible: the checker has no byte_count |
| M246 | changes_only_when | `byte_done changes only on the clock after (bit_count == 3'd7)` | 36634 | not expressible: the checker has no bit_count, byte_done |
| M247 | changes_only_when | `rw changes only on the clock after !sck_d` | 3289 | not expressible: the checker has no rw |
| M248 | changes_only_when | `rw changes only on the clock after !sdio_oe` | 3289 | not expressible: the checker has no rw |
| M249 | changes_only_when | `rx_shift changes only on the clock after sck_rise` | 130272 (restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no rx_shift |
| M250 | changes_only_when | `crc changes only on the clock after !sck_d` | 142958 | not expressible: the checker has no crc |
| M251 | changes_only_when | `held_data changes only on the clock after byte_done` | 7360 | not expressible: the checker has no byte_done, held_data |
| M252 | changes_only_when | `held_data changes only on the clock after (spi_state == 3'd2)` | 7360 | not expressible: the checker has no held_data |
| M253 | changes_only_when | `held_valid changes only on the clock after !rw` | 4261 | not expressible: the checker has no held_valid, rw |
| M254 | changes_only_when | `held_valid changes only on the clock after !sck_d` | 4261 | not expressible: the checker has no held_valid |
| M255 | changes_only_when | `tx_shift changes only on the clock after sck_fall` | 31282 (restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no tx_shift |
| M256 | changes_only_when | `tx_shift changes only on the clock after rw` | 31282 | not expressible: the checker has no rw, tx_shift |
| M257 | changes_with | `sdio_out changes only on a clock where rw` | 14227 | not expressible: the checker has no rw |
| M258 | changes_with | `sdio_out changes only on a clock where !sck_d` | 14227 | `($past(rst_n) && $changed(sdio_out)) |-> !dut_sck_d` |
| M259 | changes_with | `sdio_oe changes only on a clock where rw` | 3237 | not expressible: the checker has no rw |
| M260 | changes_with | `addr changes only on a clock where (bit_count == 3'd0)` | 14184 | not expressible: the checker has no bit_count |
| M261 | changes_with | `wr_en changes only on a clock where (bit_count == 3'd0)` | 10571 | not expressible: the checker has no bit_count |
| M262 | changes_with | `wr_en changes only on a clock where held_valid` | 10571 | not expressible: the checker has no held_valid |
| M263 | changes_with | `wdata changes only on a clock where wr_en` | 5219 | not expressible: the checker has no wdata |
| M264 | changes_with | `rd_first changes only on a clock where (spi_state == 3'd3)` | 3268 | `($past(rst_n) && $changed(rd_first)) |-> (dut_spi_state == 3'd3)` |
| M265 | changes_with | `rd_first changes only on a clock where (bit_count == 3'd7)` | 3268 | not expressible: the checker has no bit_count |
| M266 | changes_with | `rd_byte_done changes only on a clock where sdio_oe` | 10128 | `($past(rst_n) && $changed(rd_byte_done)) |-> sdio_oe` |
| M267 | changes_with | `rd_byte_done changes only on a clock where (spi_state_next == 3'd4)` | 10128 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M268 | changes_with | `integrity_ok changes only on a clock where cs_n_d` | 2932 | `($past(rst_n) && $changed(integrity_ok)) |-> dut_cs_n_d` |
| M269 | changes_with | `integrity_ok changes only on a clock where (bit_count == 3'd0)` | 2932 | not expressible: the checker has no bit_count |
| M270 | changes_with | `txn_abort changes only on a clock where cs_n_d` | 2064 | `($past(rst_n) && $changed(txn_abort)) |-> dut_cs_n_d` |
| M271 | changes_with | `txn_abort changes only on a clock where !rw` | 2064 | not expressible: the checker has no rw |
| M272 | changes_with | `cs_n_d changes only on a clock where !sdio_oe` | 8362 | `($past(rst_n) && $changed(dut_cs_n_d)) |-> !sdio_oe` |
| M273 | changes_with | `cs_fall changes only on a clock where (spi_state_next == 3'd1)` | 8380 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))), spi_state_next as dut_spi_state one clock later (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M274 | changes_with | `byte_count changes only on a clock where (bit_count == 3'd0)` | 21899 | not expressible: the checker has no bit_count, byte_count |
| M275 | changes_with | `rw changes only on a clock where (bit_count == 3'd0)` | 3289 | not expressible: the checker has no bit_count, rw |
| M276 | changes_with | `rw changes only on a clock where !sdio_oe` | 3289 | not expressible: the checker has no rw |
| M277 | changes_with | `sck_timeout changes only on a clock where (spi_state_next == 3'd5)` | 272 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M278 | changes_with | `rx_shift changes only on a clock where sck_d` | 130272 | not expressible: the checker has no rx_shift |
| M279 | changes_with | `held_data changes only on a clock where (bit_count == 3'd0)` | 7360 | not expressible: the checker has no bit_count, held_data |
| M280 | changes_with | `held_data changes only on a clock where held_valid` | 7360 | not expressible: the checker has no held_data, held_valid |
| M281 | changes_with | `held_valid changes only on a clock where (bit_count == 3'd0)` | 4261 | not expressible: the checker has no bit_count, held_valid |
| M282 | changes_with | `held_valid changes only on a clock where !rw` | 4261 | not expressible: the checker has no held_valid, rw |
| M283 | changes_with | `tx_shift changes only on a clock where rw` | 31282 | not expressible: the checker has no rw, tx_shift |
| M284 | changes_with | `tx_shift changes only on a clock where !sck_d` | 31282 | not expressible: the checker has no tx_shift |
| M285 | changes_need_input | `sdio_out changes only within 1 clock of a change of an input` | 14227 (delay 1) | not expressible: the checker has no rdata |
| M286 | changes_need_input | `addr changes only within 2 clocks of a change of an input` | 14184 (delay 2) | not expressible: the checker has no rdata |
| M287 | changes_need_input | `wr_en changes only within 2 clocks of a change of an input` | 10571 (delay 2) | not expressible: the checker has no rdata |
| M288 | changes_need_input | `wdata changes only within 1 clock of a change of an input` | 5219 (delay 1) | not expressible: the checker has no rdata, wdata |
| M289 | changes_need_input | `rd_first changes only within 1 clock of a change of an input` | 3268 (delay 1) | not expressible: the checker has no rdata |
| M290 | changes_need_input | `rd_byte_done changes only within 1 clock of a change of an input` | 10128 (delay 1) | not expressible: the checker has no rdata |
| M291 | changes_need_input | `integrity_ok changes only within 2 clocks of a change of an input` | 2932 (delay 2) | not expressible: the checker has no rdata |
| M292 | changes_need_input | `txn_abort changes only within 2 clocks of a change of an input` | 2064 (delay 2) | not expressible: the checker has no rdata |
| M293 | changes_need_input | `bit_count changes only within 1 clock of a change of an input` | 148217 (delay 1) | not expressible: the checker has no bit_count, rdata |
| M294 | changes_need_input | `byte_count changes only within 1 clock of a change of an input` | 21899 (delay 1) | not expressible: the checker has no byte_count, rdata |
| M295 | changes_need_input | `byte_done changes only within 1 clock of a change of an input` | 36634 (delay 1) | not expressible: the checker has no byte_done, rdata |
| M296 | changes_need_input | `rx_byte changes only within 1 clock of a change of an input` | 187090 (delay 1) | not expressible: the checker has no rdata, rx_byte |
| M297 | changes_need_input | `rw changes only within 1 clock of a change of an input` | 3289 (delay 1) | not expressible: the checker has no rdata, rw |
| M298 | changes_need_input | `rx_shift changes only within 1 clock of a change of an input` | 130265 (delay 1) | not expressible: the checker has no rdata, rx_shift |
| M299 | changes_need_input | `crc changes only within 1 clock of a change of an input` | 142958 (delay 1) | not expressible: the checker has no crc, rdata |
| M300 | changes_need_input | `held_data changes only within 1 clock of a change of an input` | 7360 (delay 1) | not expressible: the checker has no held_data, rdata |
| M301 | changes_need_input | `held_valid changes only within 1 clock of a change of an input` | 4261 (delay 1) | not expressible: the checker has no held_valid, rdata |
| M302 | changes_need_input | `tx_shift changes only within 1 clock of a change of an input` | 31282 (delay 1) | not expressible: the checker has no rdata, tx_shift |
| M303 | pulse_width | `sdio_out is high at least 2 clocks at a time` | 7127 (pulses 7127) | `($past(rst_n) && $past(rst_n, 2) && $fell(sdio_out)) |-> ($past(sdio_out, 2))` |
| M304 | pulse_width | `sdio_oe is high at least 2 clocks at a time` | 1624 (pulses 1624) | `($past(rst_n) && $past(rst_n, 2) && $fell(sdio_oe)) |-> ($past(sdio_oe, 2))` |
| M305 | pulse_width | `rd_first is high at most 1 clock at a time` | 1634 (pulses 1634) | `($past(rst_n) && $past(rd_first)) |-> !rd_first` |
| M306 | pulse_width | `rd_byte_done is high at most 1 clock at a time` | 5064 (pulses 5064) | `($past(rst_n) && $past(rd_byte_done)) |-> !rd_byte_done` |
| M307 | pulse_width | `integrity_ok is high at most 1 clock at a time` | 1466 (pulses 1466) | `($past(rst_n) && $past(integrity_ok)) |-> !integrity_ok` |
| M308 | pulse_width | `txn_abort is high at most 1 clock at a time` | 1032 (pulses 1032) | `($past(rst_n) && $past(txn_abort)) |-> !txn_abort` |
| M309 | pulse_width | `byte_done is high at most 1 clock at a time` | 18318 (pulses 18318) | not expressible: the checker has no byte_done |
| M310 | pulse_width | `sck_timeout is high at most 1 clock at a time` | 136 (pulses 136) | not expressible: the checker has no sck_timeout |
| M311 | pulse_width | `held_valid is high at least 4 clocks at a time` | 2144 (pulses 2144) | not expressible: the checker has no held_valid |
| M312 | min_gap | `sdio_out stays low at least 2 clocks between pulses` | 7036 (gaps 7036) | `($past(rst_n) && $past(rst_n, 2) && $rose(sdio_out)) |-> (!$past(sdio_out, 2))` |
| M313 | counter_step | `bit_count steps only by hold, +1, clear to 0` | 148013 (steps hold 2139458, inc 148013, dec 0, clear 204) | not expressible: the checker has no bit_count |
| M314 | counter_step | `byte_count steps only by hold, +1, clear to 0` | 18148 (steps hold 2265776, inc 18148, dec 0, clear 3751) | not expressible: the checker has no byte_count |
| M315 | counter_step | `idle_counter steps only by hold, +1, clear to 0` | 1892441 (steps hold 135307, inc 1892441, dec 0, clear 259927) | `$past(rst_n) |-> ((dut_idle_counter == $past(dut_idle_counter)) || (dut_idle_counter == $past(dut_idle_counter) + 1'b1) || (dut_idle_counter == '0))` |
| M316 | counter_bound | `byte_count tops out at 15: from there it only holds or clears` | 109741 (held 109741; numeric bound over traces built with different parameters) | not expressible: the checker has no byte_count |
| M317 | transitions | `spi_state steps only 0->1, 1->0, 1->2, 1->3, 1->5, 2->0, 2->5, 3->0, 3->4, 3->5, 4->0, 4->5, 5->0` | 13990 (steps 0->1 4209, 1->0 301, 1->2 2198, 1->3 1671, 1->5 27, 2->0 2105, 2->5 65, 3->0 26, 3->4 1624, 3->5 16, 4->0 1586, 4->5 27, 5->0 135) | `($past(rst_n) && $changed(dut_spi_state)) |-> ((($past(dut_spi_state) == 3'd0) && (dut_spi_state == 3'd1)) || (($past(dut_spi_state) == 3'd1) && (dut_spi_state == 3'd0)) || (($past(dut_spi_state) == 3'd1) && (dut_spi_state == 3'd2)) || (($past(dut_spi_state) == 3'd1) && (dut_spi_state == 3'd3)) || (($past(dut_spi_state) == 3'd1) && (dut_spi_state == 3'd5)) || (($past(dut_spi_state) == 3'd2) && (dut_spi_state == 3'd0)) || (($past(dut_spi_state) == 3'd2) && (dut_spi_state == 3'd5)) || (($past(dut_spi_state) == 3'd3) && (dut_spi_state == 3'd0)) || (($past(dut_spi_state) == 3'd3) && (dut_spi_state == 3'd4)) || (($past(dut_spi_state) == 3'd3) && (dut_spi_state == 3'd5)) || (($past(dut_spi_state) == 3'd4) && (dut_spi_state == 3'd0)) || (($past(dut_spi_state) == 3'd4) && (dut_spi_state == 3'd5)) || (($past(dut_spi_state) == 3'd5) && (dut_spi_state == 3'd0)))` |
| M318 | transitions | `spi_state_next steps only 0->1, 1->0, 1->2, 1->3, 1->5, 2->0, 2->5, 3->0, 3->4, 3->5, 4->0, 4->5, 5->0` | 13954 (steps 0->1 4171, 1->0 301, 1->2 2198, 1->3 1671, 1->5 27, 2->0 2106, 2->5 65, 3->0 26, 3->4 1625, 3->5 16, 4->0 1586, 4->5 27, 5->0 135; restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M319 | implies_and | `(cs_n && !cs_rise) -> !sdio_oe` | 95163 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `(cs_n && !((~(dut_cs_n_d) & cs_n))) |-> !sdio_oe` |
| M320 | implies_and | `(sck && cs_fall) -> !sdio_out` | 20 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | `(sck && ((dut_cs_n_d & ~(cs_n)))) |-> !sdio_out` |
| M321 | implies_and | `(!sck && !sck_fall) -> !wr_en` | 1065085 (restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | `(!sck && !((dut_sck_d & ~(sck)))) |-> !wr_en` |
| M322 | implies_and | `(!sck && (spi_state_next == 3'd4)) -> sdio_oe` | 476779 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M323 | implies_and | `(!sck && (spi_state_next == 3'd2)) -> (spi_state == 3'd2)` | 327361 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M324 | implies_and | `(!sck && (spi_state_next == 3'd3)) -> (spi_state == 3'd3)` | 97486 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M325 | implies_and | `(sdio_oe && !rd_byte_done) -> !byte_done` | 948664 | not expressible: the checker has no byte_done |
| M326 | implies_and | `(sck && (spi_state == 3'd5)) -> !sck_timeout` | 9035 | not expressible: the checker has no sck_timeout |
| M327 | implies_and | `(!cs_n && (spi_state == 3'd5)) -> (spi_state_next == 3'd5)` | 18491 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M328 | implies_and | `(!sdio_oe && (spi_state_next == 3'd4)) -> (spi_state == 3'd3)` | 1625 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M329 | implies_and | `(sdio_in && (spi_state == 3'd5)) -> !sck_timeout` | 8475 | not expressible: the checker has no sck_timeout |
| M330 | implies_and | `(sck && (spi_state == 3'd5)) -> (spi_state_next == 3'd5)` | 9035 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M331 | implies_and | `(sdio_out && (spi_state == 3'd5)) -> !sck_timeout` | 7982 | not expressible: the checker has no sck_timeout |
| M332 | implies_and | `(sck_rise && cs_fall) -> !sdio_out` | 20 (restated: sck_rise as ((~(dut_sck_d) & sck)), cs_fall as ((dut_cs_n_d & ~(cs_n))) (sck_rise, cs_fall defined by its RTL expression, confirmed on every trace)) | `(((~(dut_sck_d) & sck)) && ((dut_cs_n_d & ~(cs_n)))) |-> !sdio_out` |
| M333 | implies_and | `(!sck_rise && (spi_state_next == 3'd4)) -> sdio_oe` | 911180 (restated: sck_rise as ((~(dut_sck_d) & sck)), spi_state_next as dut_spi_state one clock later (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M334 | implies_and | `(!cs_fall && (spi_state_next == 3'd1)) -> (spi_state == 3'd1)` | 361783 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))), spi_state_next as dut_spi_state one clock later (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M335 | implies_and | `(!byte_done && (spi_state_next == 3'd2)) -> (spi_state == 3'd2)` | 645479 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M336 | implies_and | `(!byte_done && (spi_state_next == 3'd3)) -> (spi_state == 3'd3)` | 193319 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M337 | implies_and | `((spi_state_next == 3'd5) && !sck_timeout) -> (spi_state == 3'd5)` | 18490 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M338 | implies_and | `((spi_state == 3'd3) && (spi_state_next inside {3'd3, 3'd5})) -> !byte_done` | 193335 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M339 | implies_and | `(sck && (spi_state_next == 3'd1)) -> !held_valid` | 163469 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M340 | implies_and | `(sck && (spi_state_next == 3'd1)) -> !rw` | 163469 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M341 | implies_and | `(sck_rise && (spi_state inside {3'd1, 3'd2, 3'd5})) -> !sck_timeout` | 93806 (restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no sck_timeout |
| M342 | implies_and | `(sck && cs_fall) -> (bit_count == 3'd0)` | 20 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no bit_count |
| M343 | implies_and | `((spi_state == 3'd1) && (spi_state_next inside {3'd2, 3'd3})) -> (bit_count == 3'd7)` | 3869 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M344 | implies_and | `((spi_state == 3'd1) && (spi_state_next inside {3'd2, 3'd3})) -> byte_done` | 3869 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M345 | implies_and | `(!sck && (spi_state_next == 3'd3)) -> rw` | 97486 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M346 | implies_and | `((spi_state_next == 3'd5) && (spi_state inside {3'd1, 3'd2, 3'd3})) -> sck_timeout` | 108 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M347 | implies_and | `(sck_rise && (spi_state == 3'd2)) -> (spi_state_next == 3'd2)` | 60378 (restated: sck_rise as ((~(dut_sck_d) & sck)), spi_state_next as dut_spi_state one clock later (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M348 | implies_and | `(sck_fall && (spi_state == 3'd3)) -> (spi_state_next == 3'd3)` | 13205 (restated: sck_fall as ((dut_sck_d & ~(sck))), spi_state_next as dut_spi_state one clock later (sck_fall defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M349 | implies_and | `(sdio_oe && byte_done) -> (spi_state_next == 3'd4)` | 5064 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M350 | implies_and | `(!cs_rise && (spi_state == 3'd5)) -> (spi_state_next == 3'd5)` | 18491 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)), spi_state_next as dut_spi_state one clock later (cs_rise defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M351 | implies_and | `((spi_state_next == 3'd4) && (bit_count inside {3'd0, 3'd1, 3'd2, 3'd3, 3'd4, 3'd5, 3'd6})) -> sdio_oe` | 836186 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M352 | implies_and | `(sck_fall && (spi_state_next == 3'd1)) -> (spi_state == 3'd1)` | 27378 (restated: sck_fall as ((dut_sck_d & ~(sck))), spi_state_next as dut_spi_state one clock later (sck_fall defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M353 | implies_and | `(!sck_rise && (spi_state_next == 3'd2)) -> (spi_state == 3'd2)` | 592532 (restated: sck_rise as ((~(dut_sck_d) & sck)), spi_state_next as dut_spi_state one clock later (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M354 | implies_and | `((spi_state_next == 3'd3) && rw) -> (spi_state == 3'd3)` | 193319 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M355 | implies_and | `(byte_done && (spi_state_next == 3'd5)) -> (spi_state == 3'd5)` | 329 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M356 | implies_and | `((spi_state == 3'd2) && (spi_state_next == 3'd5)) -> !byte_done` | 65 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M357 | implies_and | `(sck && cs_fall) -> !held_valid` | 20 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no held_valid |
| M358 | implies_and | `(sck && cs_fall) -> !rw` | 20 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no rw |
| M359 | next_and | `(cs_n && (spi_state == 3'd1)) |=> txn_abort` | 301 | `$past(rst_n) && (cs_n && (dut_spi_state == 3'd1)) |=> txn_abort` |
| M360 | next_and | `(sck && cs_fall) |=> !sdio_out` | 20 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (sck && ((dut_cs_n_d & ~(cs_n)))) |=> !sdio_out` |
| M361 | next_and | `(byte_done && (spi_state == 3'd3)) |=> sdio_oe` | 1624 | not expressible: the checker has no byte_done |
| M362 | next_and | `(cs_rise && (spi_state == 3'd1)) |=> txn_abort` | 301 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (((~(dut_cs_n_d) & cs_n)) && (dut_spi_state == 3'd1)) |=> txn_abort` |
| M363 | next_and | `(sck && (spi_state == 3'd5)) |=> !sck_timeout` | 9035 | not expressible: the checker has no sck_timeout |
| M364 | next_and | `(sck && (spi_state == 3'd5)) |=> (spi_state_next == 3'd5)` | 9035 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M365 | next_and | `(sdio_in && (spi_state == 3'd5)) |=> !sck_timeout` | 8475 | not expressible: the checker has no sck_timeout |
| M366 | next_and | `(sdio_out && (spi_state == 3'd5)) |=> !sck_timeout` | 7982 | not expressible: the checker has no sck_timeout |
| M367 | next_and | `(sck_rise && cs_fall) |=> !sdio_out` | 20 (restated: sck_rise as ((~(dut_sck_d) & sck)), cs_fall as ((dut_cs_n_d & ~(cs_n))) (sck_rise, cs_fall defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (((~(dut_sck_d) & sck)) && ((dut_cs_n_d & ~(cs_n)))) |=> !sdio_out` |
| M368 | next_and | `((spi_state == 3'd1) && (spi_state_next inside {3'd2, 3'd3, 3'd5})) |=> !byte_done` | 3896 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M369 | next_and | `((bit_count == 3'd7) && (spi_state inside {3'd3, 3'd5})) |=> !sck_timeout` | 26772 | not expressible: the checker has no bit_count, sck_timeout |
| M370 | next_and | `((spi_state == 3'd1) && (spi_state_next inside {3'd2, 3'd3})) |=> (bit_count == 3'd0)` | 3869 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M371 | next_and | `(byte_done && (spi_state == 3'd2)) |=> held_valid` | 7430 | not expressible: the checker has no byte_done, held_valid |
| M372 | next_and | `(sck_rise && (spi_state == 3'd2)) |=> (spi_state_next == 3'd2)` | 60372 (restated: sck_rise as ((~(dut_sck_d) & sck)), spi_state_next as dut_spi_state one clock later (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M373 | next_and | `(sdio_oe && byte_done) |=> (spi_state_next == 3'd4)` | 5064 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M374 | next_and | `((spi_state == 3'd5) && (bit_count inside {3'd1, 3'd2, 3'd3, 3'd4, 3'd6, 3'd7})) |=> (spi_state_next == 3'd5)` | 13516 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M375 | next_and | `((spi_state == 3'd3) && (spi_state_next inside {3'd4, 3'd5})) |=> !byte_done` | 1640 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M376 | next_and | `((bit_count == 3'd3) && (spi_state inside {3'd3, 3'd5})) |=> !sck_timeout` | 26526 | not expressible: the checker has no bit_count, sck_timeout |
| M377 | next_and | `(!sdio_oe && (spi_state_next == 3'd4)) |=> (bit_count == 3'd0)` | 1624 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M378 | next_and | `(byte_done && (spi_state == 3'd2)) |=> (spi_state_next == 3'd2)` | 7430 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M379 | next_and | `(byte_done && (spi_state == 3'd3)) |=> (spi_state_next == 3'd4)` | 1624 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M380 | next_and | `(sck_rise && (spi_state == 3'd5)) |=> (spi_state_next == 3'd5)` | 2186 (restated: sck_rise as ((~(dut_sck_d) & sck)), spi_state_next as dut_spi_state one clock later (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M381 | next_and | `(!sdio_oe && (spi_state_next == 3'd4)) |=> !byte_done` | 1624 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M382 | next_and | `((spi_state == 3'd5) && !held_valid) |=> !sck_timeout` | 10789 | not expressible: the checker has no held_valid, sck_timeout |
| M383 | next_and | `((spi_state == 3'd3) && (spi_state_next == 3'd4)) |=> (bit_count == 3'd0)` | 1624 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M384 | next_and | `(byte_done && (spi_state == 3'd5)) |=> (spi_state_next == 3'd5)` | 329 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M385 | next_and | `(sdio_oe && (spi_state_next == 3'd5)) |=> !byte_done` | 27 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M386 | next_and | `(sck && (spi_state_next == 3'd5)) |=> !sck_timeout` | 9103 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M387 | next_and | `(sdio_in && (spi_state_next == 3'd5)) |=> !sck_timeout` | 8468 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M388 | next_and | `(sdio_out && (spi_state_next == 3'd5)) |=> !sck_timeout` | 7982 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M389 | next_and | `((spi_state == 3'd5) && rw) |=> !sck_timeout` | 3788 | not expressible: the checker has no rw, sck_timeout |
| M390 | next_and | `((bit_count == 3'd0) && (spi_state == 3'd5)) |=> !sck_timeout` | 2713 | not expressible: the checker has no bit_count, sck_timeout |
| M391 | next_and | `((bit_count == 3'd6) && (spi_state == 3'd5)) |=> !sck_timeout` | 2506 | not expressible: the checker has no bit_count, sck_timeout |
| M392 | next_and | `((bit_count == 3'd5) && (spi_state == 3'd5)) |=> !sck_timeout` | 2397 | not expressible: the checker has no bit_count, sck_timeout |
| M393 | next_and | `((bit_count == 3'd4) && (spi_state == 3'd5)) |=> !sck_timeout` | 2319 | not expressible: the checker has no bit_count, sck_timeout |
| M394 | next_and | `((bit_count == 3'd1) && (spi_state == 3'd5)) |=> !sck_timeout` | 1809 | not expressible: the checker has no bit_count, sck_timeout |
| M395 | next_and | `((spi_state_next == 3'd5) && (spi_state inside {3'd1, 3'd2, 3'd3})) |=> !sck_timeout` | 108 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M396 | next_and | `(sdio_oe && (spi_state_next == 3'd5)) |=> !sck_timeout` | 27 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M397 | next_and | `((spi_state_next == 3'd3) && !rw) |=> !byte_done` | 1671 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M398 | next_and | `((spi_state_next == 3'd5) && (bit_count inside {3'd0, 3'd1, 3'd3, 3'd4, 3'd5, 3'd6, 3'd7})) |=> !sck_timeout` | 16483 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M399 | cond_const | `(spi_state == 3'd1) -> byte_count == 0` | 365980 | not expressible: the checker has no byte_count |
| M400 | cond_const | `(spi_state == 3'd3) -> byte_count == 1` | 194986 | not expressible: the checker has no byte_count |
| M401 | cond_const | `integrity_ok -> crc == 0` | 1466 | not expressible: the checker has no crc |
| M402 | cond_const | `cs_n_d -> idle_counter == 0` | 99372 | `dut_cs_n_d |-> (dut_idle_counter == 0)` |
| M403 | cond_const | `wr_en -> idle_counter == 0` | 5286 | `wr_en |-> (dut_idle_counter == 0)` |
| M404 | cond_eq | `integrity_ok -> bit_count == spi_state` | 1466 | not expressible: the checker has no bit_count |
| M405 | cond_eq | `integrity_ok -> bit_count == spi_state_next` | 1466 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M406 | cond_eq | `wr_en -> spi_state == spi_state_next` | 5286 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M407 | cond_eq | `rd_byte_done -> spi_state == spi_state_next` | 5064 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M408 | cond_load | `cs_fall |=> bit_count == $past(spi_state)` | 4209 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no bit_count |
| M409 | cond_load | `integrity_ok |=> bit_count == $past(spi_state)` | 1466 | not expressible: the checker has no bit_count |
| M410 | cond_load | `integrity_ok |=> bit_count == $past(spi_state_next)` | 1466 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M411 | cond_load | `integrity_ok |=> spi_state == $past(bit_count)` | 1466 | not expressible: the checker has no bit_count |
| M412 | cond_load | `rd_byte_done |=> spi_state_next == $past(spi_state)` | 5064 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M413 | cond_load | `rd_first |=> tx_shift == $past(rdata)` | 1634 | not expressible: the checker has no rdata, tx_shift |
| M414 | change_follows | `sdio_out changes only 0 clocks after a change of tx_shift` | 14227 (delay 0) | not expressible: the checker has no tx_shift |
| M415 | change_follows | `sdio_out changes only 0 clocks after a change of sck_fall` | 14227 (delay 0; restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(sdio_out)) |-> $changed(((dut_sck_d & ~(sck))))` |
| M416 | change_follows | `sdio_oe changes only 0 clocks after a change of spi_state` | 3237 (delay 0) | `($past(rst_n) && $changed(sdio_oe)) |-> $changed(dut_spi_state)` |
| M417 | change_follows | `sdio_oe changes only 1 clock after a change of spi_state_next` | 3237 (delay 1; restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M418 | change_follows | `addr changes only 1 clock after a change of byte_done` | 14184 (delay 1) | not expressible: the checker has no byte_done |
| M419 | change_follows | `addr changes only 1 clock after a change of sck_rise` | 14184 (delay 1; restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $past(rst_n, 2) && $changed(addr)) |-> ($past(((~(dut_sck_d) & sck)), 1) != $past(((~(dut_sck_d) & sck)), 2))` |
| M420 | change_follows | `wr_en changes only 1 clock after a change of byte_done` | 10571 (delay 1) | not expressible: the checker has no byte_done |
| M421 | change_follows | `wr_en changes only 1 clock after a change of sck_rise` | 10571 (delay 1; restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $past(rst_n, 2) && $changed(wr_en)) |-> ($past(((~(dut_sck_d) & sck)), 1) != $past(((~(dut_sck_d) & sck)), 2))` |
| M422 | change_follows | `wdata changes only 0 clocks after a change of wr_en` | 5219 (delay 0) | not expressible: the checker has no wdata |
| M423 | change_follows | `wdata changes only 0 clocks after a change of byte_count` | 5219 (delay 0) | not expressible: the checker has no byte_count, wdata |
| M424 | change_follows | `rd_first changes only 0 clocks after a change of sck_fall` | 3268 (delay 0; restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(rd_first)) |-> $changed(((dut_sck_d & ~(sck))))` |
| M425 | change_follows | `rd_byte_done changes only 0 clocks after a change of byte_done` | 10128 (delay 0) | not expressible: the checker has no byte_done |
| M426 | change_follows | `rd_byte_done changes only 0 clocks after a change of sck_rise` | 10128 (delay 0; restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $changed(rd_byte_done)) |-> $changed(((~(dut_sck_d) & sck)))` |
| M427 | change_follows | `integrity_ok changes only 1 clock after a change of cs_rise` | 2932 (delay 1; restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $past(rst_n, 2) && $changed(integrity_ok)) |-> ($past(((~(dut_cs_n_d) & cs_n)), 1) != $past(((~(dut_cs_n_d) & cs_n)), 2))` |
| M428 | change_follows | `txn_abort changes only 1 clock after a change of cs_rise` | 2064 (delay 1; restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | `($past(rst_n) && $past(rst_n, 2) && $changed(txn_abort)) |-> ($past(((~(dut_cs_n_d) & cs_n)), 1) != $past(((~(dut_cs_n_d) & cs_n)), 2))` |
| M429 | change_follows | `cs_n_d changes only 0 clocks after a change of spi_state` | 8362 (delay 0) | `($past(rst_n) && $changed(dut_cs_n_d)) |-> $changed(dut_spi_state)` |
| M430 | change_follows | `cs_n_d changes only 1 clock after a change of spi_state_next` | 8362 (delay 1; restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M431 | change_follows | `byte_done changes only 0 clocks after a change of sck_rise` | 36634 (delay 0; restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no byte_done |
| M432 | change_follows | `rw changes only 0 clocks after a change of spi_state` | 3289 (delay 0) | not expressible: the checker has no rw |
| M433 | change_follows | `rw changes only 0 clocks after a change of byte_count` | 3289 (delay 0) | not expressible: the checker has no byte_count, rw |
| M434 | change_follows | `rx_shift changes only 0 clocks after a change of rx_byte` | 130272 (delay 0) | not expressible: the checker has no rx_byte, rx_shift |
| M435 | change_follows | `rx_shift changes only 0 clocks after a change of sck_d` | 130272 (delay 0) | not expressible: the checker has no rx_shift |
| M436 | change_follows | `held_data changes only 0 clocks after a change of byte_count` | 7360 (delay 0) | not expressible: the checker has no byte_count, held_data |
| M437 | change_follows | `held_data changes only 0 clocks after a change of byte_done` | 7360 (delay 0) | not expressible: the checker has no byte_done, held_data |
| M438 | change_follows | `held_valid changes only 0 clocks after a change of byte_count` | 4261 (delay 0) | not expressible: the checker has no byte_count, held_valid |
| M439 | change_follows | `tx_shift changes only 0 clocks after a change of sck_fall` | 31282 (delay 0; restated: sck_fall as ((dut_sck_d & ~(sck))) (sck_fall defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no tx_shift |
| M440 | change_follows | `tx_shift changes only 0 clocks after a change of sck_d` | 31282 (delay 0) | not expressible: the checker has no tx_shift |
| M441 | after_reset | `!sdio_out holds on the first 28 clocks after every reset release` | 98 (delay 28) | not expressible as drafted: 28 clocks after a reset release are too many to write out with $past |
| M442 | after_reset | `!sdio_oe holds on the first 28 clocks after every reset release` | 98 (delay 28) | not expressible as drafted: 28 clocks after a reset release are too many to write out with $past |
| M443 | after_reset | `(bit_count == 3'd0) holds on the first 2 clocks after every reset release` | 98 (delay 2) | not expressible: the checker has no bit_count |
| M444 | after_reset | `!rw holds on the first 22 clocks after every reset release` | 98 (delay 22) | not expressible as drafted: 22 clocks after a reset release are too many to write out with $past |
| M445 | after_reset | `!held_valid holds on the first 28 clocks after every reset release` | 98 (delay 28) | not expressible as drafted: 28 clocks after a reset release are too many to write out with $past |
| M446 | cond_step | `wr_en |=> addr == $past(addr) + 1 or 0` | 5285 | `$past(rst_n) && wr_en |=> ((addr == $past(addr) + 1'b1) || (addr == '0))` |
| M447 | cond_step | `sck_rise |=> bit_count == $past(bit_count) + 1 or 0` | 147926 (restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | not expressible: the checker has no bit_count |
| M448 | cond_step | `(sdio_in && byte_done) |=> byte_count == $past(byte_count) + 1` | 8109 | not expressible: the checker has no byte_count, byte_done |
| M449 | cond_step | `(byte_done && (spi_state == 3'd1)) |=> byte_count == $past(byte_count) + 1` | 3869 | not expressible: the checker has no byte_count, byte_done |
| M450 | cond_step | `cs_fall |=> spi_state == $past(spi_state) + 1` | 4209 (restated: cs_fall as ((dut_cs_n_d & ~(cs_n))) (cs_fall defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && ((dut_cs_n_d & ~(cs_n))) |=> ((dut_spi_state == $past(dut_spi_state) + 1'b1))` |
| M451 | cond_step | `(!sdio_oe && (spi_state_next == 3'd4)) |=> spi_state == $past(spi_state) + 1` | 1624 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M452 | cond_step | `cs_n |=> spi_state_next == $past(spi_state_next) + 1 or 0` | 99274 (restated: spi_state_next as dut_spi_state one clock later) | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| M453 | cond_step | `(sck && wr_en) |=> idle_counter == $past(idle_counter) + 1` | 4526 | `$past(rst_n) && (sck && wr_en) |=> ((dut_idle_counter == $past(dut_idle_counter) + 1'b1))` |
| M454 | cond_step | `(!sck_rise && cs_fall) |=> idle_counter == $past(idle_counter) + 1` | 4189 (restated: sck_rise as ((~(dut_sck_d) & sck)), cs_fall as ((dut_cs_n_d & ~(cs_n))) (sck_rise, cs_fall defined by its RTL expression, confirmed on every trace)) | `$past(rst_n) && (!((~(dut_sck_d) & sck)) && ((dut_cs_n_d & ~(cs_n)))) |=> ((dut_idle_counter == $past(dut_idle_counter) + 1'b1))` |

## Likely already checked

Since: candidates that an assertion of the checker already says, by a syntactic check on the normalized text (the same body, or a stronger antecedent and a weaker consequent than an assertion's, a mutex as an implication, a contrapositive). Listed apart and not judged; open them to check the match.
Since also: "implied" - the assertions named (with the checker's own helper signals and models) imply the candidate in every build the traces were made with, proved over every value of every signal at every clock it reaches (tools/trace_mining/implied.py); an asynchronously reset helper may be reset by a pulse no edge sampled, so a guard such as out_of_reset is not read as $past(rst_n). "same text" - only the syntactic match, where the proof could not read the candidate or an assertion. Since also: "true by construction" - the drafted property is proved with no assertion at all (a restatement through the checker's own definitions that leaves a tautology): it checks nothing, and gets no verdict. Since also: the proofs read the DUT's own asynchronous reset values from its RTL (a register the reset touched reads its reset value on that clock) and the checker model registers' bounds proved by induction; "implied but after an unsampled reset pulse" - the assertions imply the candidate on every edge but the one after a reset pulse no edge sampled, which the checker's out-of-reset guard disarms and the drafted $past(rst_n) guard does not see (the drafted form may not hold there).

<details><summary>3 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Checked by | How |
|---|---|---|---:|---|---|---|
| L1 | range | `spi_state <= 5` | 2287773 | `dut_spi_state <= 3'd5` | a_state_legal | same text |
| L2 | implies | `rd_first -> (spi_state == 3'd3)` | 1634 | `rd_first |-> (dut_spi_state == 3'd3)` | a_rd_first_on_last_turn_fall | same text |
| L3 | pulse_width | `wr_en is high at most 1 clock at a time` | 5286 | `($past(rst_n) && $past(wr_en)) |-> !wr_en` | a_strobe_one_clock | same text |

</details>

## Stimulus pace

Since: candidates that most likely say only how the stimulus is paced: the same rule holds on an input that drives the signal (its changes follow that input's), so the traces cannot tell the design's rule from the stimulus's pace. Listed apart and not judged; a shadow profile with a faster or slower input is what would tell them apart.

<details><summary>7 candidate(s)</summary>

| Id | Template | Rule | Support | Property | Why |
|---|---|---|---:|---|---|
| P1 | eventually | `txn_abort is followed by integrity_ok within the run (longest wait 33300)` | 739 | not expressible as drafted: the longest wait (33300 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | integrity_ok changes only after a change of cs_n; the wait is the stimulus's |
| P2 | eventually | `(spi_state == 3'd5) is followed by integrity_ok within the run (longest wait 22818)` | 17957 | not expressible as drafted: the longest wait (22818 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | integrity_ok changes only after a change of cs_n; the wait is the stimulus's |
| P3 | eventually | `(spi_state == 3'd5) is followed by txn_abort within the run (longest wait 5773)` | 18233 | not expressible as drafted: the longest wait (5773 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | txn_abort changes only after a change of cs_n; the wait is the stimulus's |
| P4 | eventually | `(spi_state_next == 3'd5) is followed by integrity_ok within the run (longest wait 22819)` | 17957 | not expressible as drafted: the longest wait (22819 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | integrity_ok changes only after a change of cs_n; the wait is the stimulus's |
| P5 | eventually | `(spi_state_next == 3'd5) is followed by txn_abort within the run (longest wait 5774)` | 18233 | not expressible as drafted: the longest wait (5774 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | txn_abort changes only after a change of cs_n; the wait is the stimulus's |
| P6 | eventually | `sck_timeout is followed by integrity_ok within the run (longest wait 22819)` | 131 | not expressible as drafted: the longest wait (22819 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | integrity_ok changes only after a change of cs_n; the wait is the stimulus's |
| P7 | eventually | `sck_timeout is followed by txn_abort within the run (longest wait 5774)` | 134 | not expressible as drafted: the longest wait (5774 clocks) is too long to write out with $past, and the checkers' simulator has no s_eventually | txn_abort changes only after a change of cs_n; the wait is the stimulus's |

</details>

## Port wishlist

Since: signals the checker has no `dut_` port for, with the candidates and anomalies above that cannot become a property as drafted because of them - those the signal alone blocks (a port for it would make them expressible) and those it blocks with other names. Adding a port is the designer's decision; this flow never adds one.

| Signal | Role | Width | Alone | With other names | Note |
|---|---|---:|---|---|---|
| `bit_count` | internal | 3 | M35, M40, M48, M104, M107, M109, M118, M123, M125, M126, M128, M129, M131, M132, M134, M135, M137, M138, M140, M142, M236, M239, M244, M260, M261, M265, M269, M313, M342, M343, M351, M370, M374, M377, M383, M404, M405, M408, M409, M410, M411, M443, M447, N12, N13, N14, N15, N16, N17, N20, N22, N23, N24, N25 | M61, M124, M127, M130, M133, M136, M139, M141, M143, M246, M274, M275, M279, M281, M293, M369, M376, M390, M391, M392, M393, M394, M398, N6, N7, N19 | no definition over the checker's ports was found |
| `byte_done` | internal | 1 | M4, M5, M7, M8, M43, M60, M65, M77, M97, M114, M144, M148, M178, M186, M190, M196, M217, M309, M325, M335, M336, M338, M344, M349, M355, M356, M361, M368, M373, M375, M378, M379, M381, M384, M385, M418, M420, M425, M431 | M3, M6, M61, M124, M127, M130, M133, M136, M139, M141, M143, M200, M206, M212, M221, M225, M232, M246, M251, M295, M371, M397, M437, M448, M449 | no definition over the checker's ports was found |
| `sck_timeout` | internal | 1 | M9, M13, M66, M86, M98, M105, M115, M116, M117, M149, M171, M209, M210, M211, M213, M214, M277, M310, M326, M329, M331, M337, M341, M346, M363, M365, M366, M386, M387, M388, M395, M396, P6, P7, N1, N5 | M3, M6, M212, M215, M216, M369, M376, M382, M389, M390, M391, M392, M393, M394, M398 | no definition over the checker's ports was found |
| `rw` | internal | 1 | M22, M33, M67, M69, M70, M72, M79, M84, M102, M111, M151, M152, M154, M167, M169, M170, M219, M220, M222, M228, M229, M241, M247, M248, M257, M259, M271, M276, M340, M345, M354, M358, M432, M444 | M99, M168, M172, M221, M253, M256, M275, M282, M283, M297, M389, M397, M433 | no definition over the checker's ports was found |
| `held_valid` | internal | 1 | M20, M21, M38, M51, M68, M82, M106, M110, M150, M173, M174, M223, M224, M226, M230, M254, M262, M311, M339, M357, M445 | M99, M168, M172, M225, M233, M253, M280, M281, M282, M301, M371, M382, M438, N6, N7, N19 | no definition over the checker's ports was found |
| `spi_state_next` | internal | 3 | M30, M176, M180, M182, M188, M191, M192, M197, M198, M199, M201, M202, M203, M204, M205, M207, M208, P4, P5 | M200, M206, M215, M216 | no definition over the checker's ports was found |
| `rdata` | input | 8 | M285, M286, M287, M289, M290, M291, M292 | M288, M293, M294, M295, M296, M297, M298, M299, M300, M301, M302, M413 | no definition over the checker's ports was found |
| `byte_count` | internal | 4 | M245, M314, M316, M399, M400 | M274, M294, M423, M433, M436, M438, M448, M449 | no definition over the checker's ports was found |
| `tx_shift` | internal | 8 | M255, M284, M414, M439, M440 | M256, M283, M302, M413 | no definition over the checker's ports was found |
| `rx_shift` | internal | 7 | M249, M278, M435 | M23, M298, M434 | no definition over the checker's ports was found |
| `wdata` | output | 8 | M263, M422 | M232, M233, M288, M423 | no definition over the checker's ports was found |
| `crc` | internal | 8 | M250, M401 | M299 | no definition over the checker's ports was found |
| `held_data` | internal | 8 | M252 | M251, M279, M280, M300, M436, M437 | no definition over the checker's ports was found |
| `cs_fall` | internal | 1 | M28 | - | no definition over the checker's ports was found |
| `cs_rise` | internal | 1 | M29 | - | no definition over the checker's ports was found |
| `sck_fall` | internal | 1 | M27 | - | no definition over the checker's ports was found |
| `sck_rise` | internal | 1 | M26 | - | no definition over the checker's ports was found |
| `rx_byte` | internal | 8 | - | M23, M296, M434 | no definition over the checker's ports was found |

## Rare and unreached behaviour

Since: not rules - behaviour the traces reached only once or twice (a corner case nothing may check) and input combinations they never reached (a thin test or a contract that forbids them). For test-weakness notes; nothing here is judged.

- two values together on at most 2 counted clocks: `spi_state == 5 && sck_timeout == 1` (1 clock, testbench clock 185761); `sck_rise == 1 && sck_timeout == 1` (2 clocks, shadow_r2 clock 22809, shadow_r2 clock 214591)

- two values together in only one kind of trace: `sck_fall == 1 && sck_timeout == 1` (4 clocks, only in shadow); `spi_state == 3 && sck_timeout == 1` (16 clocks, only in shadow); `spi_state == 3 && spi_state_next == 5` (16 clocks, only in shadow); `cs_n_d == 1 && sck_rise == 1` (20 clocks, only in shadow); `sck == 1 && cs_fall == 1` (20 clocks, only in shadow); `sck == 1 && cs_n_d == 1` (20 clocks, only in shadow); `sck_rise == 1 && cs_fall == 1` (20 clocks, only in shadow); `spi_state == 0 && sck == 1` (20 clocks, only in shadow); `spi_state == 0 && sck_rise == 1` (20 clocks, only in shadow); `spi_state == 3 && cs_n == 1` (26 clocks, only in shadow); `spi_state == 3 && cs_rise == 1` (26 clocks, only in shadow); `spi_state == 3 && spi_state_next == 0` (26 clocks, only in shadow); `sdio_oe == 1 && sck_timeout == 1` (27 clocks, only in shadow); `sdio_oe == 1 && spi_state_next == 5` (27 clocks, only in shadow); `spi_state == 1 && sck_timeout == 1` (27 clocks, only in shadow); `spi_state == 1 && spi_state_next == 5` (27 clocks, only in shadow); `spi_state == 4 && sck_timeout == 1` (27 clocks, only in shadow); `spi_state == 4 && spi_state_next == 5` (27 clocks, only in shadow); `rw == 1 && sck_timeout == 1` (43 clocks, only in shadow); `sdio_in == 1 && sck_timeout == 1` (64 clocks, only in shadow); `sck == 1 && sck_timeout == 1` (68 clocks, only in shadow); `sdio_out == 1 && sck_timeout == 1` (69 clocks, only in shadow); `sck_d == 1 && sck_timeout == 1` (70 clocks, only in shadow); `sck_timeout == 1 && held_valid == 0` (86 clocks, only in shadow); `sdio_out == 1 && txn_abort == 1` (382 clocks, only in shadow); `rd_first == 1 && sdio_in == 1` (691 clocks, only in shadow); `wr_en == 1 && sck == 0` (759 clocks, only in shadow); `wr_en == 1 && sck_fall == 1` (759 clocks, only in shadow); `rd_byte_done == 1 && sdio_in == 1` (1602 clocks, only in shadow); `spi_state == 5 && rw == 1` (3788 clocks, only in shadow); `spi_state_next == 5 && rw == 1` (3788 clocks, only in shadow); `sdio_out == 1 && spi_state == 5` (7982 clocks, only in shadow); `sdio_out == 1 && spi_state_next == 5` (7982 clocks, only in shadow); `spi_state == 5 && held_valid == 0` (10789 clocks, only in shadow); `spi_state_next == 5 && held_valid == 0` (10789 clocks, only in shadow); `sdio_oe == 1 && sdio_in == 1` (94483 clocks, only in shadow); `spi_state == 4 && sdio_in == 1` (94483 clocks, only in shadow); `spi_state_next == 4 && sdio_in == 1` (94495 clocks, only in shadow)

- input combinations never reached: `cs_n == 0 while spi_state_next == 0`; `cs_n == 1 while spi_state_next == 1`; `cs_n == 1 while spi_state_next == 2`; `cs_n == 1 while spi_state_next == 3`; `cs_n == 1 while spi_state_next == 4`; `cs_n == 1 while spi_state_next == 5`; `sck == 1 && cs_n == 1`; `sck == 1 while spi_state_next == 0`

## Differential: testbench against shadow traces

Since: one- and two-signal rules that hold on every trace of one kind but are (most likely) broken by the other kind - a testbench rule the shadow stimulus breaks is behaviour the testbench never reaches, and the other way round. Leads for test-weakness notes, not candidates; nothing here is judged.
Since also: each rule was tested directly on the other kind's traces - "broken at" the first clock there that breaks it, or "never exercised" when its antecedent never held there (a case that kind of trace never reaches); a rule that held there too is left out.

- holds only on the testbench traces: onehot_group `$onehot0({byte_done, cs_fall, cs_rise, integrity_ok, sck_fall, txn_abort, wr_en})` (1327883; broken at shadow clock 1043); onehot_group `$onehot0({byte_done, cs_n_d, cs_rise, sck_fall, wr_en})` (1327883; broken at shadow clock 1043); onehot_group `$onehot0({cs_fall, cs_rise, integrity_ok, rd_byte_done, sck_fall, txn_abort, wr_en})` (1327883; broken at shadow clock 1043); onehot_group `$onehot0({cs_fall, cs_rise, integrity_ok, rd_first, sck_rise, txn_abort, wr_en})` (1327883; broken at shadow clock 20284); onehot_group `$onehot0({cs_fall, cs_rise, integrity_ok, sck_d, sck_rise, txn_abort})` (1327883; broken at shadow clock 20284); onehot_group `$onehot0({cs_fall, cs_rise, integrity_ok, sck_fall, sck_rise, txn_abort, wr_en})` (1327883; broken at shadow clock 1043); onehot_group `$onehot0({cs_n_d, cs_rise, rd_byte_done, sck_fall, wr_en})` (1327883; broken at shadow clock 1043); onehot_group `$onehot0({cs_n_d, cs_rise, rd_first, sck_rise, wr_en})` (1327883; broken at shadow clock 20284); onehot_group `$onehot0({cs_n_d, cs_rise, sck_d, sck_rise})` (1327883; broken at shadow clock 20284); onehot_group `$onehot0({cs_n_d, cs_rise, sck_fall, sck_rise, wr_en})` (1327883; broken at shadow clock 1043); implies `!held_valid -> !sck_timeout` (1134526; broken at shadow clock 2800); next `!held_valid |=> !sck_timeout` (1134488; broken at shadow clock 2800); next `sck_d |=> !sck_timeout` (641585; broken at shadow clock 48354); changes_only_when `rx_byte changes only on the clock after !sdio_oe` (187100; broken at shadow clock 204); changes_with `rx_byte changes only on a clock where !sdio_oe` (187100; broken at shadow clock 192); mutex `never sdio_in and sdio_oe together` (152186; broken at shadow clock 656); next `sdio_in |=> !rd_first` (152182; broken at shadow clock 185); next `sdio_in |=> !sck_timeout` (152182; broken at shadow clock 76919); next `sdio_in |=> !sdio_oe` (152182; broken at shadow clock 657); next `sdio_out |=> !sck_timeout` (133670; broken at shadow clock 14705); next `sdio_out |=> !txn_abort` (133670; broken at shadow clock 1137); changes_only_when `rx_shift changes only on the clock after !sdio_oe` (130272; broken at shadow clock 204); changes_with `rx_shift changes only on a clock where !sdio_oe` (130272; broken at shadow clock 192); changes_only_when `byte_done changes only on the clock after !sck_d` (36634; broken at shadow clock 1010); changes_with `byte_done changes only on a clock where sck` (36634; broken at shadow clock 1011); changes_with `tx_shift changes only on a clock where !sck` (31282; broken at shadow clock 1749); mutex `never cs_n_d and sck together` (26779; broken at shadow clock 20284); changes_with `sdio_out changes only on a clock where !sck` (14227; broken at shadow clock 1757); changes_only_when `addr changes only on the clock after sck` (14184; broken at shadow clock 1044); changes_with `addr changes only on a clock where sck_d` (14184; broken at shadow clock 1044)

- holds only on the shadow traces: range `idle_counter <= SCK_IDLE_TIMEOUT_CLKS` (959890; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); next `(idle_counter < SCK_IDLE_TIMEOUT_CLKS) |=> !sck_timeout` (959693; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); next `sck_rise |=> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (124079; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); next `sck_fall |=> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (124053; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); implies `cs_n_d -> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (72593; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); next `cs_n_d |=> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (72590; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); implies `cs_n -> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (72541; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); implies `byte_done -> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (15340; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); counter_bound `byte_count tops out at 7: from there it only holds or clears` (13996; broken at testbench clock 16461); implies `wr_en -> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (4955; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); next `wr_en |=> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (4954; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); implies `rd_first -> (idle_counter < SCK_IDLE_TIMEOUT_CLKS - 2)` (1349; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); next `(idle_counter >= SCK_IDLE_TIMEOUT_CLKS - 2) |=> !byte_done` (435; not tested: 'SCK_IDLE_TIMEOUT_CLKS'); next `(idle_counter >= SCK_IDLE_TIMEOUT_CLKS - 2) |=> !rd_first` (435; not tested: 'SCK_IDLE_TIMEOUT_CLKS')

## Anomalies

Each anomaly is a rule that held on its support but was broken on the events named. The property drafted is the rule itself - the one the break fails. A break is marked right after reset when it is within 2 clocks of a reset release.

| Id | Template | Rule | Support | Broken | Events | Property (the rule as mined) |
|---|---|---|---:|---|---|---|
| N1 | next | `(spi_state_next == 3'd5) |=> !sck_timeout` | 18626 (restated: spi_state_next as dut_spi_state one clock later) | 1 time | E1 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N2 | next | `cs_n_d |=> !sck_rise` | 99330 (restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | 3 times, only right after reset | E14, E16, E20 | `$past(rst_n) && dut_cs_n_d |=> !((~(dut_sck_d) & sck))` |
| N3 | next | `(spi_state == 3'd0) |=> !sck_rise` | 99330 (restated: sck_rise as ((~(dut_sck_d) & sck)) (sck_rise defined by its RTL expression, confirmed on every trace)) | 3 times, only right after reset | E14, E16, E20 | `$past(rst_n) && (dut_spi_state == 3'd0) |=> !((~(dut_sck_d) & sck))` |
| N4 | next | `cs_fall |=> !sck_rise` | 4209 (restated: sck_rise as ((~(dut_sck_d) & sck)), cs_fall as ((dut_cs_n_d & ~(cs_n))) (sck_rise, cs_fall defined by its RTL expression, confirmed on every trace)) | 3 times, only right after reset | E14, E16, E20 | `$past(rst_n) && ((dut_cs_n_d & ~(cs_n))) |=> !((~(dut_sck_d) & sck))` |
| N5 | implies | `(spi_state == 3'd5) -> !sck_timeout` | 18626 | 1 time | E1 | not expressible: the checker has no sck_timeout |
| N6 | implies_and | `((bit_count == 3'd2) && (spi_state_next == 3'd1)) -> !held_valid` | 46840 (restated: spi_state_next as dut_spi_state one clock later) | 1 time | E15 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N7 | implies_and | `((bit_count == 3'd6) && (spi_state_next == 3'd1)) -> !held_valid` | 46531 (restated: spi_state_next as dut_spi_state one clock later) | 1 time | E3 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N8 | implies_and | `(sdio_oe && sck_fall) -> (spi_state_next == 3'd4)` | 42539 (restated: sck_fall as ((dut_sck_d & ~(sck))), spi_state_next as dut_spi_state one clock later (sck_fall defined by its RTL expression, confirmed on every trace)) | 1 time | E6 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N9 | implies_and | `(sdio_oe && sck_rise) -> (spi_state_next == 3'd4)` | 40936 (restated: sck_rise as ((~(dut_sck_d) & sck)), spi_state_next as dut_spi_state one clock later (sck_rise defined by its RTL expression, confirmed on every trace)) | 1 time | E23 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N10 | next_and | `(sdio_oe && sck_rise) |=> (spi_state_next == 3'd4)` | 40936 (restated: sck_rise as ((~(dut_sck_d) & sck)), spi_state_next as dut_spi_state one clock later (sck_rise defined by its RTL expression, confirmed on every trace)) | 1 time | E23 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N11 | implies_and | `(sck_fall && (spi_state == 3'd1)) -> (spi_state_next == 3'd1)` | 27379 (restated: sck_fall as ((dut_sck_d & ~(sck))), spi_state_next as dut_spi_state one clock later (sck_fall defined by its RTL expression, confirmed on every trace)) | 1 time | E8 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N12 | implies_and | `((bit_count == 3'd5) && (spi_state == 3'd5)) -> (spi_state_next == 3'd5)` | 2397 (restated: spi_state_next as dut_spi_state one clock later) | 1 time | E26 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N13 | next_and | `((bit_count == 3'd5) && (spi_state == 3'd5)) |=> (spi_state_next == 3'd5)` | 2397 (restated: spi_state_next as dut_spi_state one clock later) | 1 time | E26 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N14 | implies_and | `(cs_n && (spi_state == 3'd5)) -> (bit_count == 3'd0)` | 135 | 1 time | E26 | not expressible: the checker has no bit_count |
| N15 | implies_and | `(cs_rise && (spi_state == 3'd5)) -> (bit_count == 3'd0)` | 135 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | 1 time | E26 | not expressible: the checker has no bit_count |
| N16 | next_and | `(cs_n && (spi_state == 3'd5)) |=> (bit_count == 3'd0)` | 135 | 1 time | E26 | not expressible: the checker has no bit_count |
| N17 | next_and | `(cs_rise && (spi_state == 3'd5)) |=> (bit_count == 3'd0)` | 135 (restated: cs_rise as ((~(dut_cs_n_d) & cs_n)) (cs_rise defined by its RTL expression, confirmed on every trace)) | 1 time | E26 | not expressible: the checker has no bit_count |
| N18 | implies_and | `(sck_fall && (spi_state == 3'd2)) -> (spi_state_next == 3'd2)` | 62527 (restated: sck_fall as ((dut_sck_d & ~(sck))), spi_state_next as dut_spi_state one clock later (sck_fall defined by its RTL expression, confirmed on every trace)) | 2 times | E9, E11 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N19 | implies_and | `((bit_count == 3'd5) && (spi_state_next == 3'd1)) -> !held_valid` | 46567 (restated: spi_state_next as dut_spi_state one clock later) | 2 times | E4, E24 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N20 | implies_and | `((bit_count == 3'd0) && (spi_state == 3'd3)) -> (spi_state_next == 3'd3)` | 24493 (restated: spi_state_next as dut_spi_state one clock later) | 2 times | E19, E21 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N21 | implies_and | `(sck_rise && (spi_state_next == 3'd5)) -> (spi_state == 3'd5)` | 2188 (restated: sck_rise as ((~(dut_sck_d) & sck)), spi_state_next as dut_spi_state one clock later (sck_rise defined by its RTL expression, confirmed on every trace)) | 2 times | E17, E23 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N22 | implies_and | `(cs_n && (bit_count == 3'd4)) -> !sdio_oe` | 390 | 2 times | E5, E22 | not expressible: the checker has no bit_count |
| N23 | implies_and | `((bit_count == 3'd6) && (spi_state == 3'd3)) -> (spi_state_next == 3'd3)` | 24287 (restated: spi_state_next as dut_spi_state one clock later) | 3 times | E13, E17, E25 | not expressible as drafted: the restatement moves a signal back through a register the DUT resets asynchronously, which a reset pulse no edge sampled clears; the checker has no out-of-reset guard to leave that edge out, so the draft would not say what was mined |
| N24 | implies_and | `(cs_n && (bit_count == 3'd3)) -> !sdio_oe` | 469 | 3 times | E2, E18, E27 | not expressible: the checker has no bit_count |
| N25 | implies_and | `(cs_n && (bit_count == 3'd2)) -> !sdio_oe` | 313 | 3 times | E7, E10, E12 | not expressible: the checker has no bit_count |

### Events

Each window shows the module's signals (or, for a large module, those involved, the state registers and the inputs), one column per clock as an assertion samples it, the break at `*0`; `R` marks a clock in reset.

**E1** - trace `testbench`, clock 185761 (VCD time 3715140011), 76555 clocks into its run of counted clocks after a reset; breaks N1, N5.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rdata            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
spi_state        5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
spi_state_next   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
sck_timeout      0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
```

**E2** - trace `testbench`, clock 289310 (VCD time 5786100013), 6585 clocks into its run of counted clocks after a reset; breaks N24.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata          255 255 255 255 255 255 255 255 255 255 255 255 255 255 255 255 255
bit_count        3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
spi_state        4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
spi_state_next   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0   0
```

**E3** - trace `shadow`, clock 6888 (VCD time 68890000), 6885 clocks into its run of counted clocks after a reset; breaks N7.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   0   0   0   0   0   0   0   0   1   0   1   0   1   0   1
cs_n             0   0   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
sdio_in          0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1   1
rdata            1   1   1   1   1   1 226 226 226 226 226 226 226 226 226 226 226
bit_count        6   6   6   6   6   6   6   6   6   0   0   1   1   2   2   3   3
spi_state        2   2   2   0   0   0   0   0   0   1   1   1   1   1   1   1   1
spi_state_next   2   2   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
held_valid       1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
```

**E4** - trace `shadow`, clock 21973 (VCD time 219740000), 134 clocks into its run of counted clocks after a reset; breaks N19.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   0   0   0   0   0   0   0   0   0   0   1   1   1   0   0
cs_n             0   0   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0
sdio_in          1   1   1   1   1   0   0   0   0   0   0   0   0   0   0   1   1
rdata          163 163 163 163 163 163 163 163 163 163 163 163 163 163 163 163 163
bit_count        5   5   5   5   5   5   5   5   5   0   0   0   0   1   1   1   1
spi_state        2   2   2   2   2   2   0   0   0   1   1   1   1   1   1   1   1
spi_state_next   2   2   2   2   2   0   0   0   1   1   1   1   1   1   1   1   1
held_valid       1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
```

**E5** - trace `shadow`, clock 61431 (VCD time 614320000), 171 clocks into its run of counted clocks after a reset; breaks N22.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   0   0
sdio_in          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   0   0
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata          116 116 116 116 116 136 136 136 136 136 136 136 136 136 136 136 136
bit_count        3   3   3   4   4   4   4   4   4   4   4   4   4   4   4   4   0
spi_state        4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   1
spi_state_next   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   1   1
```

**E6** - trace `shadow`, clock 84781 (VCD time 847820000), 20009 clocks into its run of counted clocks after a reset; breaks N8.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   1   1   1   1   0   0   0   1   1   1   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata          145 145 145 145 145 145 145 145 145 145 145 145 145 145 145 145 145
sck_fall         0   0   0   0   0   0   0   0   1   0   0   0   0   0   1   0   0
spi_state        4   4   4   4   4   4   4   4   4   5   5   5   5   5   5   5   5
spi_state_next   4   4   4   4   4   4   4   4   5   5   5   5   5   5   5   5   5
```

**E7** - trace `shadow`, clock 124119 (VCD time 1241200000), 4110 clocks into its run of counted clocks after a reset; breaks N25.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata          202 202 202 202 202 202 202 202 202 202 202 202 202 202 202 202 202
bit_count        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
spi_state        4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
spi_state_next   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0   0
```

**E8** - trace `shadow`, clock 133687 (VCD time 1336880000), 13678 clocks into its run of counted clocks after a reset; breaks N11.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   1   1   1   1   0   0   0   1   1   1   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
rdata          200 200 200 200 200 200 200 200 200 200 200 200 200 251 251 251 254
sck_fall         0   0   0   0   0   0   0   0   1   0   0   0   0   0   1   0   0
spi_state        1   1   1   1   1   1   1   1   1   5   5   5   5   5   5   5   5
spi_state_next   1   1   1   1   1   1   1   1   5   5   5   5   5   5   5   5   5
```

**E9** - trace `shadow`, clock 134372 (VCD time 1343730000), 14363 clocks into its run of counted clocks after a reset; breaks N18.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   1   1   1   1   0   0   1   1   0   0   1   1   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   0
rdata            1   1   1   1   1   1   1   1   1   1   1 254 254 254 254 254 254
sck_fall         0   0   0   0   0   0   0   0   1   0   0   0   1   0   0   0   1
spi_state        2   2   2   2   2   2   2   2   2   5   5   5   5   5   5   5   5
spi_state_next   2   2   2   2   2   2   2   2   5   5   5   5   5   5   5   5   5
```

**E10** - trace `shadow`, clock 215306 (VCD time 2153070000), 269 clocks into its run of counted clocks after a reset; breaks N25.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata           90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90  90
bit_count        2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
spi_state        4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
spi_state_next   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0   0
```

**E11** - trace `shadow`, clock 338213 (VCD time 3382140000), 22480 clocks into its run of counted clocks after a reset; breaks N18.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
sdio_in          0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1   1
rdata          178 255 255 255 255 255 255 255 255 255 255 254 254 247 247 247 247
sck_fall         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
spi_state        2   2   2   2   2   2   2   2   2   5   5   5   5   0   0   0   0
spi_state_next   2   2   2   2   2   2   2   2   5   5   5   5   0   0   0   0   0
```

**E12** - trace `shadow`, clock 359036 (VCD time 3590370000), 9116 clocks into its run of counted clocks after a reset; breaks N25.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata           69  69  69  69  69  69  69  69  69  69  69 157 157 157 157 157 157
bit_count        1   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2   2
spi_state        4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
spi_state_next   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0   0
```

**E13** - trace `shadow`, clock 452246 (VCD time 4522470000), 14308 clocks into its run of counted clocks after a reset; breaks N23.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
rdata          102 102 102 102 102   0   0   0   0   0   0   0 245 245 245 245 245
bit_count        6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6
spi_state        3   3   3   3   3   3   3   3   3   5   5   5   5   5   5   5   5
spi_state_next   3   3   3   3   3   3   3   3   5   5   5   5   5   5   5   5   5
```

**E14** - trace `shadow`, clock 460580 (VCD time 4605810000), 1 clocks into its run of counted clocks after a reset; breaks N2, N3, N4.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   R   R   .   .   .   .   .   .   .   .   .   .
sck              1   1   0   0   0   0   0   0   1   1   1   1   1   1   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rdata          255 255 255 255 255 255 255 255 255 255 255 255 255 255 255 255 255
cs_n_d           0   0   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0
sck_rise         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cs_fall          0   0   0   0   0   1   1   1   0   0   0   0   0   0   0   0   0
spi_state        2   2   2   2   2   0   0   0   1   1   1   1   1   1   1   1   1
spi_state_next   2   2   2   2   2   1   1   1   1   1   1   1   1   1   1   1   1
```

**E15** - trace `shadow`, clock 460836 (VCD time 4608370000), 257 clocks into its run of counted clocks after a reset; breaks N6.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
sdio_in          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
rdata           48  48  48  48 186 186 186 186 186 186 186 186 186 186  57  57  57
bit_count        2   2   2   2   2   2   2   2   2   0   0   0   0   0   0   0   0
spi_state        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
spi_state_next   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
held_valid       1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
```

**E16** - trace `shadow_r2`, clock 15062 (VCD time 150630000), 1 clocks into its run of counted clocks after a reset; breaks N2, N3, N4.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   R   R   R   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   0   0   0   0   0   1   1   1   1   1   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          0   0   0   1   1   1   1   1   1   1   1   1   1   1   1   1   1
rdata           38  38  38  38  38  38  38  38 211 211 211 211  99  99  99  99  99
cs_n_d           0   0   0   0   1   1   1   1   0   0   0   0   0   0   0   0   0
sck_rise         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cs_fall          0   0   0   0   1   1   1   1   0   0   0   0   0   0   0   0   0
spi_state        2   2   2   2   0   0   0   0   1   1   1   1   1   1   1   1   1
spi_state_next   2   2   2   2   1   1   1   1   1   1   1   1   1   1   1   1   1
```

**E17** - trace `shadow_r2`, clock 22809 (VCD time 228100000), 7748 clocks into its run of counted clocks after a reset; breaks N21, N23.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   0   0   0   0   0   0   1   1   1   0   0   0   1   1   1
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rdata          134 134 134 134 134 134 134 134 134 134 134 134 134  96  96  96  32
sck_rise         0   0   0   0   0   0   0   0   1   0   0   0   0   0   1   0   0
bit_count        6   6   6   6   6   6   6   6   6   7   7   7   7   7   7   0   0
spi_state        3   3   3   3   3   3   3   3   3   5   5   5   5   5   5   5   5
spi_state_next   3   3   3   3   3   3   3   3   5   5   5   5   5   5   5   5   5
```

**E18** - trace `shadow_r2`, clock 30904 (VCD time 309050000), 15843 clocks into its run of counted clocks after a reset; breaks N24.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata            0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
bit_count        3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
spi_state        4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
spi_state_next   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0   0
```

**E19** - trace `shadow_r2`, clock 99375 (VCD time 993760000), 85 clocks into its run of counted clocks after a reset; breaks N20.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
rdata           83  83  83  83  83  83  83  83  83  83  83 145 145 145 145 145 145
bit_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
spi_state        3   3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0
spi_state_next   3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0   0
```

**E20** - trace `shadow_r2`, clock 112985 (VCD time 1129860000), 1 clocks into its run of counted clocks after a reset; breaks N2, N3, N4.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   R   R   R   .   .   .   .   .   .   .   .   .   .
sck              1   1   0   0   0   0   0   0   1   1   1   1   1   1   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          1   1   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
rdata          254 254 254 254 254 254 254 254 254 254 254 254 254 254 254 254 254
cs_n_d           0   0   0   0   1   1   1   1   0   0   0   0   0   0   0   0   0
sck_rise         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
cs_fall          0   0   0   0   1   1   1   1   0   0   0   0   0   0   0   0   0
spi_state        1   1   1   1   0   0   0   0   1   1   1   1   1   1   1   1   1
spi_state_next   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
```

**E21** - trace `shadow_r2`, clock 117097 (VCD time 1170980000), 4113 clocks into its run of counted clocks after a reset; breaks N20.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   1   1   1   1   1   1   1   1   1   0   1   0   1
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
rdata           98  98  98  98  98  98  98  98  98  98  98  98  98  98  98  98  98
bit_count        0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   1   1
spi_state        3   3   3   3   3   3   3   3   3   5   5   5   5   5   5   5   5
spi_state_next   3   3   3   3   3   3   3   3   5   5   5   5   5   5   5   5   5
```

**E22** - trace `shadow_r2`, clock 154007 (VCD time 1540080000), 26298 clocks into its run of counted clocks after a reset; breaks N22.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   0   0   1   1   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata            0   0   0 190 190 190 178 178 178 178 178 178 178 178 178 178 178
bit_count        2   3   3   3   3   4   4   4   4   4   4   4   4   4   4   4   4
spi_state        4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
spi_state_next   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0   0
```

**E23** - trace `shadow_r2`, clock 214591 (VCD time 2145920000), 27913 clocks into its run of counted clocks after a reset; breaks N9, N10, N21.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   0   0   0   0   0   0   1   1   1   1   1   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0   0
sdio_in          1   1   1   1   1   1   1   1   1   1   1   1   1   0   0   0   0
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata          110 110 110 110 110 110 110 110 110 110 110 110 110 110 110 110 110
sck_rise         0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
spi_state        4   4   4   4   4   4   4   4   4   5   5   5   5   5   5   5   5
spi_state_next   4   4   4   4   4   4   4   4   5   5   5   5   5   5   5   5   5
```

**E24** - trace `shadow_r2`, clock 257129 (VCD time 2571300000), 17110 clocks into its run of counted clocks after a reset; breaks N19.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              0   0   0   0   0   0   0   0   0   0   0   0   0   1   1   1   1
cs_n             1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0   0
sdio_in          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
rdata          146 146   1   1   1   1   1 202 202 202 202 202 202 140 140 140 140
bit_count        5   5   5   5   5   5   5   5   5   0   0   0   0   0   1   1   1
spi_state        0   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1
spi_state_next   0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
held_valid       1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
```

**E25** - trace `shadow_r2`, clock 373703 (VCD time 3737040000), 118 clocks into its run of counted clocks after a reset; breaks N23.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
rdata           32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32  32
bit_count        5   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6   6
spi_state        3   3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0
spi_state_next   3   3   3   3   3   3   3   3   0   0   0   0   0   0   0   0   0
```

**E26** - trace `shadow_r2`, clock 420271 (VCD time 4202720000), 133 clocks into its run of counted clocks after a reset; breaks N12, N13, N14, N15, N16, N17.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
rdata          237 237 237 237 237 237 237 237 237 237 237 237 237 237 237 237 237
cs_rise          0   0   0   0   0   0   0   0   1   0   0   0   0   0   0   0   0
bit_count        4   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5   5
spi_state        5   5   5   5   5   5   5   5   5   0   0   0   0   0   0   0   0
spi_state_next   5   5   5   5   5   5   5   5   0   0   0   0   0   0   0   0   0
```

**E27** - trace `shadow_r2`, clock 476013 (VCD time 4760140000), 416 clocks into its run of counted clocks after a reset; breaks N24.

```
                -8  -7  -6  -5  -4  -3  -2  -1  *0   1   2   3   4   5   6   7   8
reset            .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .
sck              1   1   1   1   0   0   0   0   0   0   0   0   0   0   0   0   0
cs_n             0   0   0   0   0   0   0   0   1   1   1   1   1   1   1   1   1
sdio_in          1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1   1
sdio_oe          1   1   1   1   1   1   1   1   1   0   0   0   0   0   0   0   0
rdata           67  67  67  67  67  67  67  67  67  67  67  67  67  67  67  67  67
bit_count        2   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3   3
spi_state        4   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0
spi_state_next   4   4   4   4   4   4   4   4   0   0   0   0   0   0   0   0   0
```
