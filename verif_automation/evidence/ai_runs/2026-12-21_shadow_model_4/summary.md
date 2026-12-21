# Shadow model of `fault_arbiter` - 2026-12-21 - commit adc064c

Scratch run: `2026-12-21_015227_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 8000 clocks each, 100428 values compared, 27636 left undefined (None), 22.7 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | param:WINDOW_RUN | modelled |
| C7 | param:WINDOW_RUN | modelled |
| C8 | param:WINDOW_RUN | modelled |
| C9 | param:WINDOW_SS | modelled |
| C10 | param:BLANK_CLKS | modelled |
| C11 | param:BLANK_CLKS | not_modelled |
| C12 | port:pwm_sync | modelled |
| C13 | port:ss_active | modelled |
| C14 | port:run_active | modelled |
| C15 | port:trip_run | modelled |
| C16 | port:trip_ss | modelled |
| C17 | port:window_trip | modelled |
| C18 | port:window_trip_SS | modelled |
| C19 | port:fault_count_run_out | modelled |
| C20 | port:fault_count_ss_out | modelled |

- C1: "Rolling-window overcurrent detector." - Trailing windows of per-cycle samples, counted and compared with a threshold (C2).

- C2: "Samples the current-protection flag at the valley, one sample per switching cycle taken at the rising edge of pwm_sync, and asserts window_trip / window_trip_SS when the number of faulted cycles within the trailing window reaches the threshold for the present state." - A pwm_sync rise is a sample against the previous pwm_sync sample (both values tried after a reset). A rise in S_SS shifts the lookback's cp_sync value into the WINDOW_SS window, one in S_RUN into the WINDOW_RUN window, none in idle. 'Reaches' is count >= threshold as sampled. The clock a sample reaches its window (the rise's edge or one later, into the window of the state at the rise or at that edge) and the clock a trip follows the count (after or before this edge's update) are not stated: all are kept, so a count or a trip is None on the one clock where they differ.

- C3: "Two thresholds are used because elevated current during soft start is expected as the output capacitor charges, whereas sustained overcurrent in S_RUN is a real load fault." - window_trip compares the run count with trip_run, window_trip_SS the soft-start count with trip_ss; the rest is rationale.

- C4: "Each trip is asserted only while its own state is active: window_trip only in S_RUN, window_trip_SS only in S_SS." - window_trip is 0 on any clock with run_active 0 and window_trip_SS on any clock with ss_active 0, whatever the counts.

- C5: "The soft-start count is not cleared on the S_SS -> S_RUN transition - it holds through S_RUN for telemetry - so without the gate a count that reached trip_ss on the very edge the FSM left S_SS (or a TRIP_SS lowered during S_RUN) would hold window_trip_SS high through the whole run, and fault_cause would log an overcurrent that never happened." - No sample enters the soft-start window in S_RUN, and it is not emptied there, so fault_count_ss_out holds through S_RUN; window_trip_SS stays 0 there (C4). When the windows are emptied is not stated beyond this: the soft-start window is kept both as emptied whenever neither state is active and as emptied on entry to S_SS; the run window as emptied whenever neither state is active, on entry to S_RUN, or whenever not in S_RUN. Telemetry is None where these differ (outside the window's own state, mostly).

- C6: "WINDOW_RUN: trailing switching cycles examined while in S_RUN" - The run window holds the last WINDOW_RUN samples taken in S_RUN (6 in this build).

- C7: "A window entered from idle (neither state active) starts on the cleared cp_delay, so a pwm_rise within BLANK_CLKS clocks of the entry takes an unfaulted sample whatever cp_sync was." - The lookback is emptied on every clock with neither state active and shifts cp_sync on every other clock, so a sample whose lookback reaches back before the entry reads 0.

- C8: "The supervisor enters S_RUN only from S_SS on the same edge, so cp_delay is not cleared there and the first S_RUN sample reads the live comparator; only S_SS entry from S_OFF or S_HICCUP sees this, and loses at most one sample." - Follows from the lookback of C7: it is not emptied across S_SS -> S_RUN.

- C9: "WINDOW_SS: trailing switching cycles examined while in S_SS" - The soft-start window holds the last WINDOW_SS samples taken in S_SS (10 in this build).

- C10: "BLANK_CLKS: clocks of lookback applied to cp_sync, so the sample taken at pwm_rise reads the comparator as it was before high-side turn-on rather than during the switch-node slew." - The sample is cp_sync from BLANK_CLKS clocks before the rise. Whether that is the value sampled BLANK_CLKS edges before the rise's edge (the shift register's last stage before the edge) or BLANK_CLKS - 1 edges before (its last stage after the edge) is not stated; both are kept.

- C11: "Must be >= 2; the shift concatenation below is malformed at 1." - An elaboration constraint; this build uses 3.

- C12: "synchronised raw PWM, for the cycle boundary" - Its rise is the sampling instant (C2).

- C13: "high only while the supervisor is in S_SS" - ss_active 1 is S_SS: the soft-start window and window_trip_SS's gate.

- C14: "high only while the supervisor is in S_RUN" - run_active 1 is S_RUN: the run window and window_trip's gate; neither high is idle (C7).

- C15: "TRIP_RUN: faulted cycles within WINDOW_RUN that assert window_trip" - window_trip needs the run count >= trip_run as sampled on the clock.

- C16: "TRIP_SS: faulted cycles within WINDOW_SS that assert window_trip_SS" - window_trip_SS needs the soft-start count >= trip_ss as sampled on the clock.

- C17: "fault window exceeded while running" - As C2 and C4; None during reset.

- C18: "fault window exceeded during soft start" - As C2 and C4; None during reset.

- C19: "telemetry output" - The run window's count of faulted samples (C2, C5); None during reset, 0 after.

- C20: "telemetry output" - The soft-start window's count of faulted samples (C2, C5); None during reset, 0 after.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone, without the RTL, checker or testbench. The model is the contract's detector: a BLANK_CLKS lookback of cp_sync emptied while idle, one sample per pwm_sync rise into the window of the active state, a trailing count per window, and each trip gated by its own state with the soft-start count held through S_RUN. The readings the contract leaves open are kept as candidate states and an output is returned only where all agree: the lookback depth (BLANK_CLKS or BLANK_CLKS - 1 edges), the clock a sample counts and the clock a trip follows the count, when each window is emptied, and pwm_sync's delayed copy after a reset. No reset value is stated, so every output is None in reset; after a reset the lookback and windows are empty.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
