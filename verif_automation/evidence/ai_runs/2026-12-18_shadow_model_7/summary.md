# Shadow model of `fault_arbiter` - 2026-12-18 - commit 31b88b2

Scratch run: `2026-12-18_145528_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 8000 clocks each, 62956 values compared, 65088 left undefined (None), 10.4 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | not_modelled |
| C4 | description | modelled |
| C5 | description | modelled |
| C6 | param:BLANK_CLKS | modelled |
| C7 | param:WINDOW_RUN | modelled |
| C8 | param:WINDOW_SS | modelled |
| C9 | port:ss_active | modelled |
| C10 | port:run_active | modelled |
| C11 | port:trip_run | modelled |
| C12 | port:trip_ss | modelled |
| C13 | port:window_trip | modelled |
| C14 | port:window_trip_SS | modelled |
| C15 | port:fault_count_run_out | modelled |
| C16 | port:fault_count_ss_out | modelled |

- C1: "Rolling-window overcurrent detector." - A summary of C2.

- C2: "Samples the current-protection flag at the valley, one sample per switching cycle taken at the rising edge of pwm_sync, and asserts window_trip / window_trip_SS when the number of faulted cycles within the trailing window reaches the threshold for the present state." - On the edge that sees pwm_sync rise, one sample (cp_sync after the lookback of C6) enters the window of the present state; each trip is its window's faulted count >= its threshold (trip_run, trip_ss).

- C3: "Two thresholds are used because elevated current during soft start is expected as the output capacitor charges, whereas sustained overcurrent in S_RUN is a real load fault." - Rationale; the thresholds are inputs.

- C4: "Each trip is asserted only while its own state is active: window_trip only in S_RUN, window_trip_SS only in S_SS." - window_trip is 0 on any edge that does not sample S_RUN, window_trip_SS on any edge that does not sample S_SS.

- C5: "The soft-start count is not cleared on the S_SS -> S_RUN transition - it holds through S_RUN for telemetry" - In S_RUN the soft-start window takes no samples and keeps its count; fault_count_ss_out shows it.

- C6: "BLANK_CLKS: clocks of lookback applied to cp_sync, so the sample taken at pwm_rise reads the comparator as it was before high-side turn-on rather than during the switch-node slew." - The sample taken on a rise edge is cp_sync as sampled BLANK_CLKS edges earlier.

- C7: "WINDOW_RUN: trailing switching cycles examined while in S_RUN" - The run window holds the last WINDOW_RUN samples taken in S_RUN; unknown outside S_RUN until refilled, since what it holds there is never stated.

- C8: "WINDOW_SS: trailing switching cycles examined while in S_SS" - The soft-start window holds the last WINDOW_SS samples taken in S_SS; unknown after an edge in neither state until refilled.

- C9: "high only while the supervisor is in S_SS" - S_SS is ss_active high with run_active low; both high is ruled out by C9 and C10, and every output is None there.

- C10: "high only while the supervisor is in S_RUN" - S_RUN is run_active high with ss_active low.

- C11: "TRIP_RUN: faulted cycles within WINDOW_RUN that assert window_trip" - window_trip is 1 in S_RUN when the run count >= trip_run as sampled at this edge.

- C12: "TRIP_SS: faulted cycles within WINDOW_SS that assert window_trip_SS" - window_trip_SS is 1 in S_SS when the soft-start count >= trip_ss as sampled at this edge.

- C13: "fault window exceeded while running" - As C4 and C11.

- C14: "fault window exceeded during soft start" - As C4 and C12.

- C15: "telemetry output" - The faulted count of the run window, None while any of its samples is unknown.

- C16: "telemetry output" - The faulted count of the soft-start window, None while any of its samples is unknown.

## Divergence classes in the last harness run

| Class | Clocks | Episodes | Seeds | Verdict | Clause |
|---|---:|---:|---|---|---|
| `fault_count_run_out/value` | 33 | 2 | 3 | contract_ambiguity | C7 |
| `window_trip/model1_rtl0` | 11 | 1 | 3 | contract_ambiguity | C7 |

## Candidate change requests for the designer - nothing was changed, the RTL stays the specification until the designer decides

- `fault_count_run_out/value` - **contract_ambiguity**, clause C7: "trailing switching cycles examined while in S_RUN". Two episodes (33 clocks), each one PWM period long, starting at the rise that fills the model's run window (seed 3, clocks 3321 and 7571): the model counts 4 and 6, the RTL 3 and 5. Seed 3 only, at clocks 3216 and 7487: in both, run_active had been sampled low until 0 or 2 clocks before a rise of pwm_sync (run_active first high at 3214 with the rise at 3216; first high on the rise edge itself at 7487), and cp_sync had been high on every clock for over a hundred clocks around it, so that cycle was faulted whatever the lookback. The model takes that rise's sample into the run window; the RTL's count shows it never counted it: once the model's window is full of samples taken in S_RUN its count is one above the RTL's, and the two agree again at the next rise, when that first sample leaves the model's window. Every other run-window count and trip agrees, and no rise further into S_RUN was missed. The contract does not say whether a cycle whose rise falls within the BLANK_CLKS lookback of entering S_RUN - whose sample reads the comparator as it was before S_RUN - is one of the cycles 'examined while in S_RUN'. The model took it to be; the RTL took it not to be (it counts it as unfaulted, or takes no sample for it). The parameter description could say which cycle is the first one examined after entering S_RUN.
- `window_trip/model1_rtl0` - **contract_ambiguity**, clause C7: "trailing switching cycles examined while in S_RUN". One episode of 11 clocks (seed 3, clock 3271), the same cause as fault_count_run_out/value: trip_run fell to 3 while the model had three faulted samples taken in S_RUN (from the rises at 3216, 3239 and 3260) and the RTL's count was 2, so the model asserts window_trip and the RTL does not. Seed 3 only, at clocks 3216 and 7487: in both, run_active had been sampled low until 0 or 2 clocks before a rise of pwm_sync (run_active first high at 3214 with the rise at 3216; first high on the rise edge itself at 7487), and cp_sync had been high on every clock for over a hundred clocks around it, so that cycle was faulted whatever the lookback. The model takes that rise's sample into the run window; the RTL's count shows it never counted it: once the model's window is full of samples taken in S_RUN its count is one above the RTL's, and the two agree again at the next rise, when that first sample leaves the model's window. Every other run-window count and trip agrees, and no rise further into S_RUN was missed. The contract does not say whether a cycle whose rise falls within the BLANK_CLKS lookback of entering S_RUN - whose sample reads the comparator as it was before S_RUN - is one of the cycles 'examined while in S_RUN'. The model took it to be; the RTL took it not to be (it counts it as unfaulted, or takes no sample for it). The parameter description could say which cycle is the first one examined after entering S_RUN.

Agent's note: Written from the contract alone. Readings taken where the contract is not exact: a rise is seen on the edge that samples pwm_sync high after low; its sample is cp_sync from BLANK_CLKS edges earlier; S_RUN and S_SS are run_active and ss_active alone; each window keeps the last samples taken in its own state, the soft-start one holding through S_RUN; counts are registered, trips compare the count after the edge with the threshold at the edge (>=) and are gated by the state at the edge. Left undefined (None): every output in reset and with both states high; the run window outside S_RUN and the soft-start window after an edge in neither state, until refilled, since what they hold there is never stated; a count while any of its samples is unknown, and a trip where those samples could decide it. After the first run: the model is unchanged; the two divergence classes both come from the first rise after entering S_RUN, which the RTL does not count as a faulted cycle examined in S_RUN although cp_sync was high throughout - a place where the contract does not say which cycle is the first one examined in S_RUN.

Agent use (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0; request 2: None turns, 0 in / 0 out, $0
