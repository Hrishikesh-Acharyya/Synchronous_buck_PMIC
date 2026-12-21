# Trace-mined candidates judged for `fault_cause` - 2026-12-21 - commit cf25f6c

Scratch run: `2026-12-21_155303_mine_traces`. Models: not reported. Gate: **passed**. Properties kept: 2.

| Id | Template | Rule | Support | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|
| M1 | range | `fault_reg <= 24` | 616920 | coincidence | - | - |
| M2 | implies | `window_trip_SS -> convertor_running` | 2076 | coincidence | - | - |
| M3 | implies | `ss_active -> convertor_running` | 167098 | already_checked | a_capture_while_running, a_hold_when_stopped | - |
| M4 | implies | `run_active -> convertor_running` | 82524 | already_checked | a_capture_while_running, a_hold_when_stopped | - |
| M5 | implies | `ovp -> latch_state` | 44281 | already_checked | a_capture_while_running | - |
| M6 | implies | `episode_start -> convertor_running` | 4309 | already_checked | a_time_moves_by_known_path | - |
| M7 | mutex | `never latch_assert and ovp together` | 44281 | already_checked | a_capture_while_running | - |
| M8 | next | `uvlo_state |=> !episode_start` | 57921 | coincidence | - | - |
| M9 | next | `latch_state |=> !episode_start` | 54378 | coincidence | - | - |
| M10 | next | `latch_assert |=> !ovp` | 65082 | intended | - | kept: a_contract_latch_clears_with_trip |
| M11 | next | `latch_assert |=> !episode_start` | 65082 | coincidence | - | - |
| M12 | next | `window_trip |=> !episode_start` | 1058 | coincidence | - | - |
| M13 | next | `window_trip_SS |=> !episode_start` | 2068 | coincidence | - | - |
| M14 | bounded_response | `ovp |-> ##[1:8] convertor_running` | 29 | coincidence | - | - |
| M15 | eventually | `window_trip_SS is followed by episode_start within the run (longest wait 418)` | 1151 | coincidence | - | - |
| M16 | holds_until | `!convertor_running, once true, ends only on the clock after !latch_assert` | 367298 | coincidence | - | - |
| M17 | changes_only_when | `ovp changes only on the clock after !latch_assert` | 290 | intended | - | kept: a_contract_no_ovp_after_trip |
| M18 | changes_need_input | `fault_time changes only within 1 clock of a change of an input` | 7196 | already_checked | a_time_moves_by_known_path, a_capture_while_running, a_read_clears | - |
| M19 | changes_need_input | `fault_reg changes only within 1 clock of a change of an input` | 7959 | already_checked | a_capture_while_running, a_hold_when_stopped, a_read_clears | - |
| M20 | changes_need_input | `convertor_running changes only within 0 clocks of a change of an input` | 11849 | already_checked | a_capture_while_running, a_hold_when_stopped | - |
| M21 | changes_need_input | `ovp changes only within 0 clocks of a change of an input` | 290 | already_checked | a_capture_while_running | - |
| M22 | changes_need_input | `episode_start changes only within 1 clock of a change of an input` | 8596 | already_checked | a_time_moves_by_known_path, a_time_at_episode_start | - |
| M23 | pulse_width | `episode_start is high at most 1 clock at a time` | 4309 | coincidence | - | - |
| M24 | min_gap | `ovp stays low at least 4 clocks between pulses` | 18 | coincidence | - | - |
| M25 | implies_and | `(!ss_active && !run_active) -> !episode_start` | 367298 | already_checked | a_time_moves_by_known_path | - |
| M26 | next_and | `(otp_state && !run_active) |=> !episode_start` | 66126 | coincidence | - | - |
| M27 | next_and | `(otp_state && !fault_reg_read_done) |=> !episode_start` | 64734 | coincidence | - | - |
| M28 | next_and | `(otp_state && ss_active) |=> !episode_start` | 567 | coincidence | - | - |
| M29 | cond_const | `episode_start -> fault_time == BIT_OC` | 4309 | already_checked | a_time_moves_by_known_path, a_capture_while_running, a_hold_when_stopped, a_read_clears | - |
| M30 | cond_const | `episode_start -> fault_reg == BIT_OC` | 4309 | already_checked | a_time_moves_by_known_path | - |
| M31 | change_follows | `fault_time changes only 0 clocks after a change of fault_reg` | 7196 | already_checked | a_time_moves_by_known_path, a_read_clears, a_capture_while_running | - |

Verdicts: intended 2, already_checked 14, coincidence 15, looks_wrong 0

## Intended

- M10 `latch_assert |=> !ovp` (support 65082): The header states the condition the OVP inference rests on: 'latch_assert is always already high on a CPLD-originated trip, and latch_state high with latch_assert low isolates an analog-origin trip. This holds only because rst_n_pin is wired to the latch's manual drain button, so the SCR and latch_assert always clear together.' So the latch never reads set with latch_assert low on the clock after latch_assert was high - latch_assert does not fall while the latch holds. If a neighbour broke that, the module would record a false OVP for a CPLD trip. No assertion states it: the checker builds causes[4] by the same rule, so it would agree with the false OVP. Kept as an input contract beside the checker's existing one, with the checker's |=> (out_of_reset -> ...) form; it is a promise of strike_counter (latch_assert set-only) and the latch read-back, written here so a violation points at them.
- M17 `ovp changes only on the clock after !latch_assert` (support 290): The same input contract as M10, said as a change: ovp, which is low on any clock latch_assert is high, does not change on the clock after it, so latch_assert never falls while the latch still reads set. The header's condition for the OVP inference (see M10). Given in this change form as well because it names the stability the inference needs; M10's form names the false OVP it would cause.

## Test-weakness notes (coincidence) - nothing is changed

the stimulus never broke it, but the module does not promise it

- M1 `fault_reg <= 24` (support 616920): 24 is OVP and LATCH set together, the largest record the testbench built. fault_reg accumulates any of its five bits over an episode, so every value up to 31 is legal: a record holding OVP, LATCH and a lower bit (an OTP, UVLO or overcurrent in the same read window) breaks it. The shadow's largest is 20.
- M2 `window_trip_SS -> convertor_running` (support 2076): A rule over inputs alone (convertor_running restated as ss_active || run_active): window_trip_SS is raised only in S_SS because fault_arbiter gates it there, and the shadow profile copies that. fault_cause promises nothing about its inputs; a window_trip_SS outside S_SS is a legal input here and is simply not captured (the testbench builds that for window_trip, N9, never for window_trip_SS).
- M8 `uvlo_state |=> !episode_start` (support 57921): On the clock after a UVLO seen while running the record is no longer empty (it was captured), and the shadow stops the converter on the next clock as the supervisor does, so no episode starts. A read on the clock a cause appears in an empty record, with the cause or the run still live on the next clock, makes the module start the episode again on that next clock (RTL: the clear wins, and a cause still asserted is captured again immediately, which E1 shows for OTP); the stimulus never landed a read on that clock for this cause.
- M9 `latch_state |=> !episode_start` (support 54378): As M8, for latch_state. A read on the clock a cause appears in an empty record, with the cause or the run still live on the next clock, makes the module start the episode again on that next clock (RTL: the clear wins, and a cause still asserted is captured again immediately, which E1 shows for OTP); the stimulus never landed a read on that clock for this cause.
- M11 `latch_assert |=> !episode_start` (support 65082): As M8, for latch_assert. A read on the clock a cause appears in an empty record, with the cause or the run still live on the next clock, makes the module start the episode again on that next clock (RTL: the clear wins, and a cause still asserted is captured again immediately, which E1 shows for OTP); the stimulus never landed a read on that clock for this cause.
- M12 `window_trip |=> !episode_start` (support 1058): As M8, for window_trip: the shadow leaves S_RUN on the clock after a trip. A read on the clock a cause appears in an empty record, with the cause or the run still live on the next clock, makes the module start the episode again on that next clock (RTL: the clear wins, and a cause still asserted is captured again immediately, which E1 shows for OTP); the stimulus never landed a read on that clock for this cause.
- M13 `window_trip_SS |=> !episode_start` (support 2068): As M8, for window_trip_SS. A read on the clock a cause appears in an empty record, with the cause or the run still live on the next clock, makes the module start the episode again on that next clock (RTL: the clear wins, and a cause still asserted is captured again immediately, which E1 shows for OTP); the stimulus never landed a read on that clock for this cause.
- M14 `ovp |-> ##[1:8] convertor_running` (support 29): A rule over inputs alone, with a support of 29: an OVP reading while stopped followed by a restart within 8 clocks is the shadow's pacing (its supervisor model restarts after a dwell). fault_cause promises nothing about when the converter runs.
- M15 `window_trip_SS is followed by episode_start within the run (longest wait 418)` (support 1151): An episode start follows a window_trip_SS only when a read has emptied the record and a cause arrives while running; the shadow's random reads and causes make that happen within 418 clocks. Nothing in the module forces another episode: a run with no later read, or no later cause, leaves the wait open.
- M16 `!convertor_running, once true, ends only on the clock after !latch_assert` (support 367298): A rule over inputs alone: with latch_assert high the converter does not start. That is the supervisor's promise (latch_assert inhibits start-up, supervisor.sv), copied by the shadow profile; fault_cause neither needs nor promises it, and the testbench drives latch_assert while running.
- M23 `episode_start is high at most 1 clock at a time` (support 4309): After an episode start the cause is captured and the record is no longer empty, unless a read lands on that same clock: then the record is still empty on the next clock, and with the cause still live and the converter running episode_start is high again - two clocks in a row. The stimulus never put a read on the first clock of a cause held for two clocks into an empty record (its reads land on single-clock causes, E16).
- M24 `ovp stays low at least 4 clocks between pulses` (support 18): A rule over inputs alone with a support of 18: the gap between latch_state pulses with latch_assert low is the stimulus's pace.
- M26 `(otp_state && !run_active) |=> !episode_start` (support 66126): OTP while not in S_RUN: in S_SS the cause is captured, so the record is not empty next clock; while stopped, the converter does not start with OTP live (the supervisor's S_OFF exit needs ~OTP, which the shadow copies). A read on the clock a cause appears in an empty record, with the cause or the run still live on the next clock, makes the module start the episode again on that next clock (RTL: the clear wins, and a cause still asserted is captured again immediately, which E1 shows for OTP); the stimulus never landed a read on that clock for this cause.
- M27 `(otp_state && !fault_reg_read_done) |=> !episode_start` (support 64734): With no read, an OTP while running is captured and the record is not empty on the next clock; an OTP while stopped would give an episode start on the next clock only if the converter started with OTP live, which the supervisor (and the shadow) never does. That start condition is the neighbour's, not this module's.
- M28 `(otp_state && ss_active) |=> !episode_start` (support 567): OTP in S_SS is captured, so the next clock's record is not empty, unless a read lands on that clock. A read on the clock a cause appears in an empty record, with the cause or the run still live on the next clock, makes the module start the episode again on that next clock (RTL: the clear wins, and a cause still asserted is captured again immediately, which E1 shows for OTP); the stimulus never landed a read on that clock for this cause.

## Already checked

- M3 `ss_active -> convertor_running` (support 167098): Restated over the ports it reads ss_active -> (run_active || ss_active), a tautology. What it says of the DUT is that its convertor_running includes S_SS: the capture gate, which the checker forms as running = ss_active || run_active and checks through the capture and hold groups (a DUT whose gate missed S_SS would hold the record in S_SS and fail group 3).
- M4 `run_active -> convertor_running` (support 82524): As M3, for S_RUN: the restated rule is a tautology, and a gate that missed S_RUN fails the capture group.
- M5 `ovp -> latch_state` (support 44281): Restated, ovp is latch_state && !latch_assert, and the rule is a tautology. The DUT's ovp reaches a port only as the OVP bit, which group 3 checks against the checker's own causes[4] built by the same header rule.
- M6 `episode_start -> convertor_running` (support 4309): episode_start has no port; its only effect is the load of fault_time, which group 6 allows only on an edge after one with the converter running, an empty record, a live cause and no read.
- M7 `never latch_assert and ovp together` (support 44281): Restated it is a tautology (ovp includes !latch_assert); the OVP inference itself - a CPLD trip, latch_state and latch_assert together, must not read as OVP - is checked through the OVP bit in group 3 (c_ovp_vs_latch covers the case).
- M18 `fault_time changes only within 1 clock of a change of an input` (support 7196): fault_time changes only on a read (to 0) or at an episode start (group 6). A read is an input pulse one clock back. An episode start needs an empty record, a live cause and the converter running on the clock before; had all three held two clocks back with no read there, the cause would have been captured then (group 3) and the record would not be empty - so one of them changed, or a read ended, between those two clocks.
- M19 `fault_reg changes only within 1 clock of a change of an input` (support 7959): fault_reg changes only by a read (group 2) or by capturing a cause while running (group 3), and holds while stopped (group 4). A newly set bit's cause was live while running one clock back; had it been so two clocks back with no read, it would already be set, so an input changed between those clocks.
- M20 `convertor_running changes only within 0 clocks of a change of an input` (support 11849): Restated, convertor_running is ss_active || run_active, which changes only with an input by construction; the DUT's gate itself is checked through the capture and hold groups (M3).
- M21 `ovp changes only within 0 clocks of a change of an input` (support 290): Restated, ovp is a function of two inputs and changes only with them; the DUT's ovp is checked through the OVP bit (M5).
- M22 `episode_start changes only within 1 clock of a change of an input` (support 8596): episode_start has no port; it reaches a port only through the load of fault_time, whose causes group 6 lists (see M18), and the load's value, group 5.
- M25 `(!ss_active && !run_active) -> !episode_start` (support 367298): episode_start includes convertor_running by definition; its only effect, the fault_time load, group 6 allows only after a running clock.
- M29 `episode_start -> fault_time == BIT_OC` (support 4309): The miner wrote the constant 0 as BIT_OC (a localparam that happens to be 0): the rule is that fault_time is 0 at every episode start. episode_start needs an empty record, and an empty record has a zero timestamp: both clear together on reset and on a read (groups 1 and 2), fault_time loads only at an episode start (group 6), and that same edge sets a bit (group 3), after which no bit clears but by a read (groups 3 and 4). So no clock has an empty record with a nonzero time.
- M30 `episode_start -> fault_reg == BIT_OC` (support 4309): The miner wrote the constant 0 as BIT_OC: the rule is that the record is empty at an episode start, which is episode_start's definition. Its effect, a timestamp loaded only into an empty record, group 6 checks.
- M31 `fault_time changes only 0 clocks after a change of fault_reg` (support 7196): fault_time changes on a read, to 0, when it was nonzero - and then the record was not empty (M29) and goes to 0 too; or at an episode start, on the edge the empty record takes its first bit. Either way fault_reg changes on the same edge.

## Anomalies

Near-rules: rules that held on a large support but broke a few times. The property kept for one is the property its break shows, never the mined rule.

| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |
|---|---|---|---:|---|---|---|---|
| N1 | holds_until | `ovp, once true, ends only on the clock after !ss_active` | 44281 | E10, E11, E12 | legal_corner_case | a_capture_while_running | - |
| N2 | min_gap | `convertor_running stays low at least 5 clocks between pulses` | 3959 | E3, E17 | legal_corner_case | - | - |
| N3 | mutex | `never ovp and window_trip_SS together` | 2076 | E20 | legal_corner_case | a_capture_while_running, a_time_at_episode_start | - |
| N4 | mutex | `never ovp and window_trip together` | 1063 | E4, E8, E15 | legal_corner_case | a_capture_while_running, a_hold_when_stopped | - |
| N5 | next | `otp_state |=> !episode_start` | 66423 | E1 | legal_corner_case | a_capture_while_running, a_time_at_episode_start, a_read_clears | - |
| N6 | next | `window_trip_SS |=> !convertor_running` | 2068 | E2 | legal_corner_case | a_capture_while_running | - |
| N7 | next | `window_trip |=> !ovp` | 1058 | E18 | legal_corner_case | a_hold_when_stopped | - |
| N8 | next | `window_trip_SS |=> !ovp` | 2068 | E20, E22 | legal_corner_case | a_capture_while_running, a_hold_when_stopped | - |
| N9 | implies | `window_trip -> convertor_running` | 1063 | E13, E14, E15 | legal_corner_case | a_hold_when_stopped | - |
| N10 | implies_and | `(latch_assert && fault_reg_read_done) -> !episode_start` | 1608 | E16 | legal_corner_case | a_read_clears, a_capture_while_running | - |
| N11 | implies_and | `(otp_state && latch_assert) -> !episode_start` | 7895 | E7, E9 | legal_corner_case | a_capture_while_running, a_time_at_episode_start | - |
| N12 | implies_and | `(otp_state && uvlo_state) -> !episode_start` | 6897 | E5, E8, E9 | legal_corner_case | a_capture_while_running, a_time_at_episode_start | - |
| N13 | implies_and | `(uvlo_state && latch_assert) -> !episode_start` | 6158 | E6, E9, E21 | legal_corner_case | a_capture_while_running, a_time_at_episode_start | - |
| N14 | implies_and | `(latch_state && fault_reg_read_done) -> !episode_start` | 1402 | E16, E16, E19 | bug_candidate | - | - |

Anomaly verdicts: legal_corner_case 13, unchecked_property 0, bug_candidate 1

### Bug candidates for human review (bug_candidate anomalies) - nothing is changed

the break looks like a fault; read the window and the reason

- N14 `(latch_state && fault_reg_read_done) -> !episode_start` (support 1402, broken 3 times): Two breaks. E16 (testbench clock 477) is N10's case and legal: a one-clock cause that is gone when the read ends. E19 (shadow_r4 clock 102767) is not: in S_SS the latch reads set with latch_assert low - an analog OVP trip - on the very clock the host read pulses. The read wins and clears the record; on the next clock ss_active is low (the converter stopped, as the supervisor stops it on latch_state), so nothing is captured, and the record stays empty with fault_time 0 through the window while latch_state is still high. The OVP trip that ended the run is never reported. That contradicts the RTL's own rationale for the clear's priority, in the fault_reg block: 'The clear branch takes priority over capture, so a read landing on the same clock as a new cause starts a clean interval. Nothing is lost - if that cause is still asserted it is captured again immediately', and the header's purpose ('by the time anyone asks why the converter shut down, the condition that caused it is usually gone. This module stores history to tell what went wrong after the fact'). Deep-dived: no unsampled pulse near E19, the read is a single-clock pulse as reg_file makes it, and the stop on the next clock is the supervisor's documented reaction to latch_state, so the window is a reachable system sequence, not a stimulus artefact. Every cause here (latch_state, latch_assert, OTP, UVLO, window_trip into S_HICCUP, window_trip_SS) ends the run on the next clock in the full design, so a read on any fault's first clock loses that fault. The checker agrees with the RTL (group 2 encodes the same priority with the same reasoning), so no assertion fails. Two documented choices combine here - clear over capture, and no capture while stopped - and the designer may accept it as a limitation, but the comment's 'Nothing is lost' does not hold.

  E16: trace `testbench`, clock 477 (VCD time 9550000)

  ```
                        -8   -7   -6   -5   -4   -3   -2   -1   *0    1    2    3    4    5    6    7    8
  reset                  .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .    .
  otp_state              0    0    0    0    0    0    1    0    0    0    0    0    0    1    0    0    0
  uvlo_state             0    0    0    0    1    0    0    0    0    0    0    0    0    0    0    0    0
  latch_state            0    0    0    0    0    0    0    0    1    0    1    0    0    0    0    0    0
  latch_assert           0    0    0    0    0    0    0    0    1    0    0    0    0    0    0    0    0
  window_trip            0    0    1    0    0    0    0    0    0    0    0    0    0    0    0    0    0
  window_trip_SS         0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
  ss_active              0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0    0
  run_active             1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    0    0
  fault_reg_read_done    0    0    1    0    1    0    1    0    1    0    1    0    0    0    0    0    1
  timestamp_ms        3310 4000 4000 4000 4000 4000 4000 4000 4000 4000 4000 4000 4100 4100 4100 4100 4100
  fault_time             0    0    0    0    0    0    0    0    0    0    0    0    0    0 4100 4100 4100
  fault_reg              0    0    0    0    0    0    0    0    0    0    0    0    0    0    4    4    4
  convertor_running      1    1    1    1    1    1    1    1    1    1    1    1    1    1    1    0    0
  ovp                    0    0    0    0    0    0    0    0    0    0    1    0    0    0    0    0    0
  episode_start          0    0    1    0    1    0    1    0    1    0    1    0    0    1    0    0    0
  ```


  E19: trace `shadow_r4`, clock 102767 (VCD time 1027680000)

  ```
                            -8       -7       -6       -5       -4       -3       -2       -1       *0        1        2        3        4        5        6        7        8
  reset                      .        .        .        .        .        .        .        .        .        .        .        .        .        .        .        .        .
  otp_state                  0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
  uvlo_state                 0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
  latch_state                0        0        0        0        0        0        0        0        1        1        1        1        1        1        1        1        1
  latch_assert               0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
  window_trip                0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
  window_trip_SS             0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
  ss_active                  1        1        1        1        1        1        1        1        1        0        0        0        0        0        0        0        0
  run_active                 0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
  fault_reg_read_done        0        0        0        1        0        0        0        0        1        0        0        0        0        0        0        0        1
  timestamp_ms               0  7392890  4879509 11399142 13798054 13798054 16777215 16777215 16089709 16089709 16777214 16777214        1 10438950 10438950        0  3184328
  fault_time                 0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
  fault_reg                  0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0        0
  convertor_running          1        1        1        1        1        1        1        1        1        0        0        0        0        0        0        0        0
  ovp                        0        0        0        0        0        0        0        0        1        1        1        1        1        1        1        1        1
  episode_start              0        0        0        0        0        0        0        0        1        0        0        0        0        0        0        0        0
  ```


### Legal corner cases

the mined rule is too strong; the break is legal

- N1 `ovp, once true, ends only on the clock after !ss_active` (support 44281, broken 3 times): A rule over inputs alone (ovp restated). E10, E11, E12: the testbench pulses latch_state for one clock in S_SS, so the OVP reading ends with ss_active still high. The latch read-back is an input; fault_cause records it and keeps the bit (group 3: no bit clears itself), which the windows show (fault_reg 16 after E10's pulse).
- N2 `convertor_running stays low at least 5 clocks between pulses` (support 3959, broken 2 times): A rule over inputs alone: E3 and E17 are testbench gaps of 3 and 1 clocks between runs (S_RUN to S_OFF to S_RUN, S_RUN to S_SS through one stopped clock). How long the converter is stopped is the supervisor's; the module only gates capture by it.
- N3 `never ovp and window_trip_SS together` (support 2076, broken 1 time): E20 (shadow_r5): the latch reads set on the same clock as window_trip_SS in S_SS - two causes at once. Both are captured on that edge (fault_reg 17, OVP and OC) and the time is stamped, as groups 3 and 5 ask.
- N4 `never ovp and window_trip together` (support 1063, broken 3 times): E4, E8, E15 (testbench): window_trip and an OVP reading on the same clock. In E4 and E8, while running, both bits are captured (17, 23); in E15 the converter is stopped and nothing is captured. Independent inputs; the record follows groups 3 and 4.
- N5 `otp_state |=> !episode_start` (support 66423, broken 1 time): E1 (testbench clock 36): OTP held for six clocks while running; a read at -1 clears the record, and on the next clock OTP is still live into an empty record, so the episode starts again and is stamped (fault_time 300, fault_reg 4 at +1). That is the RTL's documented self-correction: 'a fault still live after a read re-sets its own bit on the next clock'. Group 3 asks exactly this.
- N6 `window_trip_SS |=> !convertor_running` (support 2068, broken 1 time): A rule over inputs alone: the shadow leaves S_SS the clock after window_trip_SS, as the supervisor does; E2 is a testbench window_trip_SS after which S_SS continues. The module captures the OC bit either way.
- N7 `window_trip |=> !ovp` (support 1058, broken 1 time): E18 (shadow_r4): window_trip in S_RUN, then the converter stops and the latch reads set on the next clock with the converter stopped. The overcurrent is captured (fault_reg 1); the later OVP reading is not, since nothing is captured while stopped - the header's documented limitation, group 4.
- N8 `window_trip_SS |=> !ovp` (support 2068, broken 2 times): E20 and E22 (shadow): window_trip_SS, then an OVP reading. In E20 the OVP arrives on the trip's own clock while still in S_SS and is captured with it; in E22 it arrives the clock after S_SS ended and is not captured (group 4). Both documented.
- N9 `window_trip -> convertor_running` (support 1063, broken 3 times): E13, E14, E15 (testbench): window_trip high with the converter stopped. It is not captured - the record holds (E13's fault_reg stays 0, E14's stays 8) - which is the header's documented limitation ('A fault asserting while the converter is already stopped is not captured'), checked by group 4.
- N10 `(latch_assert && fault_reg_read_done) -> !episode_start` (support 1608, broken 1 time): E16 (testbench clock 477): latch_state and latch_assert for one clock while running, with a read on the same clock into an empty record. The read wins (the RTL's documented priority), and the cause is gone on the next clock, so it is not captured again; the testbench builds this with alternating reads on purpose. Groups 2 and 3 check the priority and the recapture.
- N11 `(otp_state && latch_assert) -> !episode_start` (support 7895, broken 2 times): E7, E9 (testbench): OTP and latch_assert on the same clock into an empty record while running - an ordinary episode start with two causes, both captured (12, 15) and stamped.
- N12 `(otp_state && uvlo_state) -> !episode_start` (support 6897, broken 3 times): E5, E8, E9 (testbench): OTP and UVLO together into an empty record while running - an ordinary episode start with two causes, captured (6, 23, 15) and stamped.
- N13 `(uvlo_state && latch_assert) -> !episode_start` (support 6158, broken 3 times): E6, E9 (testbench), E21 (shadow_r5): UVLO and latch_assert together into an empty record while running; captured (10 in E6 and E21, with the run ending on the next clock in E21) and stamped.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_contract_latch_clears_with_trip | 27 |
| c_contract_no_ovp_after_trip | 10 |

Assertions armed: 7 before, 9 after. Covers hit: 15 of 15 before, 17 of 17 after. Testbench verdict: PASS (was PASS).

## Surviving mutants against the new checker

Killed by a kept property: 0 of 7; by a kept property alone: 0. A mutant killed only by existing assertions was already caught by the checker before this run; its record has not been updated since.

| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |
|---|---|---|---|---|---|
| fault_cause.138.AIM.4 | AIM.4 | accepted | survived | - | - |
| fault_cause.209.AIM.16 | AIM.16 | accepted | killed | - | a_capture_while_running |
| fault_cause.209.AIM.34 | AIM.34 | accepted | killed | - | a_capture_while_running |
| fault_cause.209.AIM.53 | AIM.53 | accepted | killed | - | a_capture_while_running |
| fault_cause.209.AIM.77 | AIM.77 | accepted | killed | - | a_capture_while_running |
| fault_cause.138.AIM.84 | AIM.84 | accepted | killed | - | a_time_moves_by_known_path |
| fault_cause.104.AIM.86 | AIM.86 | accepted | survived | - | - |

## Checker additions

```diff
--- a/sva/telemetry/fault_cause_sva.sv
+++ b/sva/telemetry/fault_cause_sva.sv
@@ -382,2 +382,93 @@
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: TRACE-MINED CHECKERS
+         From candidates M10, M17 (judged intended) of the fault_cause trace-
+         mining run (make mine), by the mine_traces task, passed by its gate:
+         lint clean, the module's testbench passing on the real RTL, every
+         cover hit. Everything above this banner is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 7 (trace-mined candidate M10):
+         INPUT CONTRACT. The OVP inference reads latch_state high with
+         latch_assert low as an analog trip. That is sound only because a CPLD
+         trip raises latch_assert first and the latch and latch_assert clear
+         together (rst_n is the drain button): so on the clock after
+         latch_assert was high the latch never reads set with latch_assert low.
+         A violation would log a CPLD trip as OVP; this points at
+         strike_counter or the latch read-back, not at fault_cause.
+*/
+
+// mined: next `latch_assert |=> !ovp`, support 65082 (antecedent held on
+// testbench 29, shadow 1561, shadow_r2 4400, shadow_r3 7661, shadow_r4 12206,
+// shadow_r5 15472, shadow_r6 11527, shadow_r7 12226 clocks); restated:
+// restated: ovp as (latch_state && !latch_assert) (ovp defined on the value
+// combinations the traces reached)
+
+property p_contract_latch_clears_with_trip;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && latch_assert |=> (out_of_reset -> !(latch_state && !latch_assert));
+
+endproperty
+
+a_contract_latch_clears_with_trip: assert property (p_contract_latch_clears_with_trip)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_contract_latch_clears_with_trip: the latch read back set with latch_assert low on the clock after latch_assert was high, which would record a CPLD trip as OVP"));
+
+  end
+
+c_contract_latch_clears_with_trip: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && latch_assert && latch_state);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 8 (trace-mined candidate M17):
+         INPUT CONTRACT. On the clock after latch_assert is high, the OVP
+         reading (latch_state with latch_assert low) does not change: a CPLD
+         trip and the latch it sets clear together, by reset alone, so
+         latch_assert never falls while the latch reads set. The same condition
+         as the trip contract above, stated as stability; both point at the
+         neighbours, not at fault_cause.
+*/
+
+// mined: changes_only_when `ovp changes only on the clock after
+// !latch_assert`, support 290 (tested on testbench 498, shadow 15807,
+// shadow_r2 31655, shadow_r3 63168, shadow_r4 126449, shadow_r5 126427,
+// shadow_r6 126477, shadow_r7 126439 clocks); restated: restated: ovp as
+// (latch_state && !latch_assert) (ovp defined on the value combinations the
+// traces reached)
+
+property p_contract_no_ovp_after_trip;
+
+  @(posedge clk) disable iff (!rst_n)
+    $past(rst_n) && latch_assert |=> (out_of_reset -> $stable(latch_state && !latch_assert));
+
+endproperty
+
+a_contract_no_ovp_after_trip: assert property (p_contract_no_ovp_after_trip)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_contract_no_ovp_after_trip: the OVP reading changed on the clock after latch_assert was high"));
+
+  end
+
+c_contract_no_ovp_after_trip: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && latch_assert && $past(latch_assert));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
```

Agent's note: 31 candidates, 14 anomalies. The handwritten checker models the record whole (capture, hold, read, timestamp), so every candidate about fault_reg and fault_time is already checked; most of the rest are rules over inputs alone, restated through the two definitions the miner found (convertor_running = run_active || ss_active, ovp = latch_state && !latch_assert), which say nothing about the DUT once restated. Two input contracts are added (M10, M17), the header's own condition for the OVP inference: latch_assert does not fall while the latch reads set. They are the same contract said two ways. Bug candidate N14, event E19: a host read on the first clock of a fault that also ends the run loses the fault for good, contrary to the RTL comment 'Nothing is lost'. In the full design every cause ends the run on the next clock, so the window is any fault coinciding with a read; a capture of the read clock's causes after the clear, or no clear of bits set on that clock, would keep it - the designer's call. Tool notes: the miner wrote the constant 0 as the localparam BIT_OC in M29 and M30 (fault_time == BIT_OC), a bit index standing in for a 24-bit timestamp value; and episode_start was found no definition over the checker's ports because fault_reg has more than max_state_values values, though it is convertor_running && (fault_reg == 0) && a cause. Test weaknesses: the testbench never builds a read on the first clock of a cause held for two or more clocks into an empty record (M23, M8 to M13 and M26 to M28 all depend on it), never raises window_trip_SS outside S_SS, never sets more than OVP and LATCH together (record values above 24), and the shadow's supervisor model never starts with OTP or latch_assert live. The differential shows the testbench drives the converter on after a trip and with causes while stopped (window_trip -> convertor_running, latch_assert |=> !convertor_running hold only on the shadow), which the shadow, faithful to the supervisor, never does.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: not reported
