# Trace-mined candidates judged for `fault_cause` - 2026-12-21 - commit 4422d23

Scratch run: `2026-12-21_201524_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 0.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `fault_reg <= 24` | 616920 | coincidence | - | - |
| M2 | implies | `window_trip_SS -> convertor_running` | 2076 | coincidence | - | - |
| M3 | next | `uvlo_state |=> !episode_start` | 57921 | coincidence | - | - |
| M4 | next | `latch_state |=> !episode_start` | 54378 | coincidence | - | - |
| M5 | next | `latch_assert |=> !episode_start` | 65082 | coincidence | - | - |
| M6 | next | `window_trip |=> !episode_start` | 1058 | coincidence | - | - |
| M7 | next | `window_trip_SS |=> !episode_start` | 2068 | coincidence | - | - |
| M8 | bounded_response | `ovp |-> ##[1:8] convertor_running` | 29 | coincidence | - | - |
| M9 | eventually | `window_trip_SS is followed by episode_start within the run (longest wait 418)` | 1151 | coincidence | - | - |
| M10 | holds_until | `!convertor_running, once true, ends only on the clock after !latch_assert` | 367298 | coincidence | - | - |
| M11 | changes_need_input | `fault_time changes only within 1 clock of a change of an input` | 7196 | already_checked | a_time_moves_by_known_path, a_capture_while_running, a_hold_when_stopped, a_read_clears | - |
| M12 | pulse_width | `episode_start is high at most 1 clock at a time` | 4309 | coincidence | - | - |
| M13 | min_gap | `ovp stays low at least 4 clocks between pulses` | 18 | coincidence | - | - |
| M14 | cond_const | `episode_start -> fault_time == 0` | 4309 | already_checked | a_time_moves_by_known_path, a_capture_while_running, a_hold_when_stopped, a_read_clears, a_reset_clears | - |
| M15 | change_follows | `fault_time changes only 0 clocks after a change of fault_reg` | 7196 | already_checked | a_time_moves_by_known_path, a_capture_while_running, a_read_clears, a_hold_when_stopped | - |

Verdicts: intended 0, already_checked 3, coincidence 12, looks_wrong 0

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M1 `fault_reg <= 24` (support 616920): 24 is OVP plus LATCH (bits 4 and 3). Any OR of the five bits is a legal record (OVP with OTP, LATCH with UVLO and OC, ...): the shadow never ran with latch_assert high (the supervisor holds S_OFF once it is), so its records stop at 20 or below, and the testbench never combined OVP and LATCH with a third cause in one record. Records 25 to 31 are reachable.
- M2 `window_trip_SS -> convertor_running` (support 2076): Inputs alone: window_trip_SS comes only in S_SS because fault_arbiter gates it there; the shadow copies that and the testbench follows it. For fault_cause a trip outside S_SS or S_RUN is legal input and is simply not captured (group 4).
- M3 `uvlo_state |=> !episode_start` (support 57921): episode_start on the clock after the cause needs an empty record with a cause live: while running with no read the cause sets its bit on the first edge (group 3), so the record is not empty after it. The rule breaks legally when a read lands on the cause's clock while the cause stays live and the converter keeps running (the header's 'a fault still live after a read re-sets its own bit on the next clock'), or when the converter starts with the cause already live; the shadow stops the converter on every cause as the supervisor does and the testbench did that read only with otp (N5, E1). Not a promise of fault_cause.
- M4 `latch_state |=> !episode_start` (support 54378): episode_start on the clock after the cause needs an empty record with a cause live: while running with no read the cause sets its bit on the first edge (group 3), so the record is not empty after it. The rule breaks legally when a read lands on the cause's clock while the cause stays live and the converter keeps running (the header's 'a fault still live after a read re-sets its own bit on the next clock'), or when the converter starts with the cause already live; the shadow stops the converter on every cause as the supervisor does and the testbench did that read only with otp (N5, E1). Not a promise of fault_cause.
- M5 `latch_assert |=> !episode_start` (support 65082): episode_start on the clock after the cause needs an empty record with a cause live: while running with no read the cause sets its bit on the first edge (group 3), so the record is not empty after it. The rule breaks legally when a read lands on the cause's clock while the cause stays live and the converter keeps running (the header's 'a fault still live after a read re-sets its own bit on the next clock'), or when the converter starts with the cause already live; the shadow stops the converter on every cause as the supervisor does and the testbench did that read only with otp (N5, E1). Not a promise of fault_cause.
- M6 `window_trip |=> !episode_start` (support 1058): episode_start on the clock after the cause needs an empty record with a cause live: while running with no read the cause sets its bit on the first edge (group 3), so the record is not empty after it. The rule breaks legally when a read lands on the cause's clock while the cause stays live and the converter keeps running (the header's 'a fault still live after a read re-sets its own bit on the next clock'), or when the converter starts with the cause already live; the shadow stops the converter on every cause as the supervisor does and the testbench did that read only with otp (N5, E1). Not a promise of fault_cause.
- M7 `window_trip_SS |=> !episode_start` (support 2068): episode_start on the clock after the cause needs an empty record with a cause live: while running with no read the cause sets its bit on the first edge (group 3), so the record is not empty after it. The rule breaks legally when a read lands on the cause's clock while the cause stays live and the converter keeps running (the header's 'a fault still live after a read re-sets its own bit on the next clock'), or when the converter starts with the cause already live; the shadow stops the converter on every cause as the supervisor does and the testbench did that read only with otp (N5, E1). Not a promise of fault_cause.
- M8 `ovp |-> ##[1:8] convertor_running` (support 29): Inputs alone, and thin (29 met, 148 still open at a reset or a trace's end): an OVP reading followed by the converter running within 8 clocks is the stimulus's state pattern, not a promise; fault_cause only gates capture on running.
- M9 `window_trip_SS is followed by episode_start within the run (longest wait 418)` (support 1151): Not expressible (a 418-clock wait). A trip in S_SS starts an episode only if the record is empty; that one always came within the run is the stimulus's pace of host reads. With no read the record stays non-empty and no episode starts, which is legal (two episodes merge, header LIMITATION).
- M10 `!convertor_running, once true, ends only on the clock after !latch_assert` (support 367298): Inputs alone: once latch_assert is high the supervisor holds S_OFF until a reset. That is the supervisor's promise, copied by the shadow; for fault_cause, running with latch_assert high is legal input, and the testbench drives it on purpose (the checker header's system-level note).
- M12 `episode_start is high at most 1 clock at a time` (support 4309): Two episode starts in a row happen legally when a read lands on the episode's first clock while its cause stays live and the converter keeps running: the read clears, the record is empty again, and the live cause starts a new episode on the next clock (header: the clear branch takes priority; groups 2, 3 and 5 check each step). The testbench never put a read on an episode's first clock (E1 has the read one clock later, with the record already set).
- M13 `ovp stays low at least 4 clocks between pulses` (support 18): Inputs alone: the spacing of latch_state pulses without latch_assert is the stimulus's. fault_cause samples whatever OVP reading is present on each clock.

## Already checked

- M11 `fault_time changes only within 1 clock of a change of an input` (support 7196): fault_time changes only on the edge after a read (to 0; the read pulse is an input change one clock back) or after an episode start (group 6). An episode start needs an empty record with a cause live while running and no read; the record was empty the clock before either because a read had just cleared it (read_done changed), or because it was already empty, and then by groups 3 and 4 the cause or running was not there the clock before, so an input changed. Reset releases are excluded by the guard's $past(rst_n, 2).
- M14 `episode_start -> fault_time == 0` (support 4309): The record and its timestamp are empty together: both are cleared by reset and by a read (groups 1 and 2), fault_time moves to a new value only on an edge that starts an episode, which by group 3 also makes the record non-empty (group 6), and a non-empty record empties only by a read. So an empty record, the antecedent's fault_reg == 0, always carries fault_time 0.
- M15 `fault_time changes only 0 clocks after a change of fault_reg` (support 7196): fault_time changes only on a read or an episode start (group 6). An episode start takes the record from empty to non-empty on the same edge (group 3); a read that changes fault_time found it non-zero, so the record was non-empty too (the invariant of M14) and is cleared on that edge.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | holds_until | `ovp, once true, ends only on the clock after !ss_active` | 44281 | E6, E7, E8 | legal_corner_case | a_capture_while_running | - |
| N2 | min_gap | `convertor_running stays low at least 5 clocks between pulses` | 3959 | E3, E12 | legal_corner_case | a_hold_when_stopped | - |
| N3 | mutex | `never ovp and window_trip_SS together` | 2076 | E14 | legal_corner_case | a_capture_while_running, a_time_at_episode_start | - |
| N4 | mutex | `never ovp and window_trip together` | 1063 | E4, E5, E11 | legal_corner_case | a_capture_while_running, a_hold_when_stopped | - |
| N5 | next | `otp_state |=> !episode_start` | 66423 | E1 | legal_corner_case | a_read_clears, a_capture_while_running, a_time_at_episode_start | - |
| N6 | next | `window_trip_SS |=> !convertor_running` | 2068 | E2 | legal_corner_case | a_capture_while_running, a_time_at_episode_start | - |
| N7 | next | `window_trip |=> !ovp` | 1058 | E13 | legal_corner_case | a_hold_when_stopped | - |
| N8 | next | `window_trip_SS |=> !ovp` | 2068 | E14, E15 | legal_corner_case | a_capture_while_running, a_hold_when_stopped | - |
| N9 | implies | `window_trip -> convertor_running` | 1063 | E9, E10, E11 | legal_corner_case | a_hold_when_stopped | - |

Anomaly verdicts: legal_corner_case 9, unchecked_property 0, bug_candidate 0

### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `ovp, once true, ends only on the clock after !ss_active` (support 44281, broken 3 times): E6, E7, E8 (testbench clocks 341, 357, 362): the testbench raises latch_state for one clock with latch_assert low in S_SS, an OVP reading that ends while ss_active stays high. A one-clock OVP reading is legal input; each was captured as bit 4 (fault_reg 16 or 20 the clock after) and the record behaves as group 3 says.
- N2 `convertor_running stays low at least 5 clocks between pulses` (support 3959, broken 2 times): E3 (testbench clock 102, run_active low for 3 clocks) and E12 (testbench clock 494, one clock between S_RUN and S_SS): the converter stops for fewer than 5 clocks. A short stop is legal input; fault_cause only gates capture on running, and the record held while stopped (group 4).
- N3 `never ovp and window_trip_SS together` (support 2076, broken 1 time): E14 (shadow_r5 clock 67914): an OVP reading and window_trip_SS on the same clock in S_SS; both are captured (fault_reg 17, OVP and OC, the clock after) with the timestamp of that clock. Legal input, recorded as group 3 asks.
- N4 `never ovp and window_trip together` (support 1063, broken 3 times): E4, E5 (testbench clocks 119, 149) and E11 (clock 465): the testbench drives an OVP reading together with window_trip, while running (both captured, 17 and 23) or stopped (E11, nothing captured). Legal combinations of inputs, recorded as groups 3 and 4 say.
- N5 `otp_state |=> !episode_start` (support 66423, broken 1 time): E1 (testbench clock 36): a read lands while otp_state is live in S_RUN; the record and timestamp clear (group 2), and on the next clock the still-live OTP starts a new episode, fault_reg 4 and fault_time 300 one clock later. That is the header's self-correction ('a fault still live after a read re-sets its own bit on the next clock'), which holds here because the converter keeps running.
- N6 `window_trip_SS |=> !convertor_running` (support 2068, broken 1 time): E2 (testbench clock 52): window_trip_SS for two clocks in S_SS and the converter stays in S_SS; in the full design the supervisor would leave, but for fault_cause it is legal input: the trip is captured (fault_reg 1, fault_time 410) and the record holds until the read.
- N7 `window_trip |=> !ovp` (support 1058, broken 1 time): E13 (shadow_r4 clock 81520): a window_trip in S_RUN captured as OC, then on the next clock S_RUN is left and latch_state reads set with latch_assert low. The OVP reading comes with the converter stopped, so it is not captured (fault_reg stays 1), as the header's limitation 'a fault asserting while the converter is already stopped is not captured' says.
- N8 `window_trip_SS |=> !ovp` (support 2068, broken 2 times): E14 (shadow_r5 clock 67914, as N3) and E15 (shadow_r6 clock 102993): an OVP reading on the clock after a window_trip_SS. In E15 ss_active has fallen on that clock, so OVP is not captured (fault_reg 1); in E14 it arrives with the trip in S_SS and is captured. Both are what groups 3 and 4 say.
- N9 `window_trip -> convertor_running` (support 1063, broken 3 times): E9, E10, E11 (testbench clocks 380, 453, 465): the testbench raises window_trip with the converter stopped; nothing is captured (fault_reg stays as it was), the documented meaning of the register (faults that interrupted operation).

Agent's note: 15 candidates and 9 anomalies; no new property. The handwritten groups model the record and its timestamp completely (capture, hold, clear, episode timestamp, the paths of fault_time), so every DUT-side candidate is implied (M11, M14, M15) and the rest are rules over inputs or over episode_start that hold only because the shadow stops the converter on every cause, as the supervisor does, and the testbench never puts a read on an episode's first clock. Test weaknesses: no read on the first clock of an episode with the cause still live (two episode starts in a row, M12); no record combining OVP and LATCH with a third cause (M1); the shadow never runs with latch_assert high, so LATCH is captured only in the testbench. On the first edge after a reset no edge sampled, groups 2 to 6 are disarmed by out_of_reset and group 1 checks only edges that sample rst_n low, so nothing checks that the asynchronous reset emptied fault_reg and fault_time on that edge; the traces hold no such pulse.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
