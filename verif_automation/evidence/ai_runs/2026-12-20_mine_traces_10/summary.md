# Trace-mined candidates judged for `fault_cause` - 2026-12-20 - commit 3d2780c

Scratch run: `2026-12-20_232148_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | implies | `ss_active -> convertor_running` | 81414 | already_checked | a_capture_while_running, a_hold_when_stopped | - |
| M2 | implies | `run_active -> convertor_running` | 80495 | already_checked | a_capture_while_running, a_hold_when_stopped | - |
| M3 | implies | `ovp -> latch_state` | 20719 | already_checked | a_capture_while_running, a_time_moves_by_known_path | - |
| M4 | implies | `episode_start -> convertor_running` | 3109 | already_checked | a_time_moves_by_known_path, a_hold_when_stopped | - |
| M5 | mutex | `never latch_assert and ovp together` | 20719 | already_checked | a_capture_while_running | - |
| M6 | changes_need_input | `fault_time changes only within 1 clock of a change of an input` | 5547 | already_checked | a_time_moves_by_known_path, a_capture_while_running | - |
| M7 | changes_need_input | `fault_reg changes only within 1 clock of a change of an input` | 6917 | already_checked | a_read_clears, a_capture_while_running, a_hold_when_stopped | - |
| M8 | changes_need_input | `convertor_running changes only within 0 clocks of a change of an input` | 4316 | already_checked | a_capture_while_running, a_hold_when_stopped | - |
| M9 | changes_need_input | `ovp changes only within 0 clocks of a change of an input` | 1336 | already_checked | a_capture_while_running | - |
| M10 | changes_need_input | `episode_start changes only within 1 clock of a change of an input` | 5934 | already_checked | a_time_at_episode_start, a_time_moves_by_known_path | - |
| M11 | pulse_width | `episode_start is high at most 2 clocks at a time` | 3050 | coincidence | - | - |

Verdicts: intended 0, already_checked 10, coincidence 1, looks_wrong 0

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M11 `episode_start is high at most 2 clocks at a time` (support 3050): episode_start stays high a second clock when a read lands on the clock it was high (the clear wins, so the record is still empty on the next clock and the live cause starts the episode again); it would stay high a third clock if a second read came on the very next clock, which the module allows and the shadow stimulus (a read about one clock in forty) never produced with a live cause, an empty record and the converter running. In the system reg_file's read pulse comes once per SPI transaction, so back-to-back pulses do not occur, but nothing in fault_cause depends on that, and the stamp episode_start drives is checked by groups 5 and 6 whatever its width.

## Already checked

- M1 `ss_active -> convertor_running` (support 81414): convertor_running is ss_active || run_active by its own line, the capture gate. Restated over the ports the rule is ss_active -> (ss_active || run_active), which says nothing; what matters is that the gate is that OR, and the checker builds its own running the same way and checks the record against it on every clock: capture while running (group 3) and hold while stopped (group 4). A gate that missed S_SS would leave a live cause uncaptured in S_SS and fail group 3.
- M2 `run_active -> convertor_running` (support 80495): As M1 for run_active: a gate that missed S_RUN fails group 3 on the first live cause in S_RUN, and one open while stopped fails group 4.
- M3 `ovp -> latch_state` (support 20719): ovp is latch_state && !latch_assert, the header's inference of an analog trip. Its only effect is the OVP bit (and the episode start it can cause); the checker forms the same inference in causes[4] and group 3 requires the bit to be set exactly when that inference was live while running, so an ovp that rose without latch_state would set a bit the checker's causes did not have.
- M4 `episode_start -> convertor_running` (support 3109): episode_start opens an episode only while the converter is running (header: a fault asserting while the converter is already stopped is not captured). Its only effect is the fault_time stamp, and group 6 allows a stamp only off an edge with the checker's running high, an empty record, a live cause and no read; group 4 forbids the record changing while stopped.
- M5 `never latch_assert and ovp together` (support 20719): Never latch_assert and ovp together is the OVP inference itself: the CPLD's own trip is never read as an analog one. The checker's causes[4] is latch_state && !latch_assert, so an ovp high with latch_assert high would set the OVP bit where the checker expects none and fail group 3 (the case is built: c_ovp_vs_latch).
- M6 `fault_time changes only within 1 clock of a change of an input` (support 5547): fault_time changes only on the edge after a read (to zero) or after an episode start (to that edge's timestamp) - group 6 lists exactly those paths. A read is an input pulse one clock back, and an episode can start only on a clock with a live cause and an empty record, which needs a read or a newly live cause or a converter newly running (a live cause while running is captured at once, group 3). In the shadow traces timestamp_ms changes on half the clocks, so the mined rule is nearly empty there; the precise rule is the checked one.
- M7 `fault_reg changes only within 1 clock of a change of an input` (support 6917): Every change of fault_reg is a read clearing it (group 2) or new causes ORed in while running (group 3); while stopped it holds (group 4). A new cause either is an input that just changed or was live already, in which case it was captured already unless a read had just cleared it - an input pulse one clock back. The groups state the precise rule the mined one approximates.
- M8 `convertor_running changes only within 0 clocks of a change of an input` (support 4316): convertor_running is a combinational OR of two inputs, so it changes with them by construction; what it gates is checked against the checker's own running by groups 3 and 4.
- M9 `ovp changes only within 0 clocks of a change of an input` (support 1336): ovp is a combinational function of latch_state and latch_assert, so it changes with them by construction; its effect, the OVP bit, is checked against the checker's own inference by group 3.
- M10 `episode_start changes only within 1 clock of a change of an input` (support 5934): episode_start is a combinational function of the inputs and fault_reg, and fault_reg changes only as groups 2 to 4 allow. Its only effect is the fault_time stamp, which groups 5 and 6 check on the edge the record goes non-empty and on every change of fault_time.

## Anomalies

The miner listed no anomaly (no near-rule).

Agent's note: Eleven candidates, no anomaly, no property added. Every candidate is a rule over the module's three combinational internals (convertor_running, ovp, episode_start) or a loose form of a rule the handwritten groups already state exactly: the checker builds its own capture gate and cause vector from the inputs and checks the record and the timestamp against them on every clock, which is everything those internals reach. The traces saturated after four shadow rounds (240,558 clocks, no new feature in the last two) and the quality report names no unreached value; the shadow profile is strong for this module. The one coincidence (M11) points at a case nobody builds - read pulses on two consecutive clocks with a live cause - which the module handles by the same clear-wins rule groups 2 and 6 check.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
