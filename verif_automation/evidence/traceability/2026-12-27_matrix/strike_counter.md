# strike_counter

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_3 (17 clauses); 1 mine_traces runs (4 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| strike_counter.R001 | assertion | active | Counts hiccup retries and gives up after MAX_STRIKES. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R002 | assertion | active | Each entry into the hiccup state is one strike; the strike level sets the cool-down int... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R003 | assertion | active | A sustained fault-free period in S_RUN clears the count, so unrelated transients separa... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R004 | assertion | active | The clean run counts pwm_sync falling edges from the first clock of a fault-free stretc... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R005 | assertion | active | clean_run_target changes only in S_OFF (reg_file), where run_active is low and the coun... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R006 | assertion | active | latch_assert is set-only: once high it stays high until rst_n. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R007 | cross_module | active | rst_n_pin is wired to the latch's manual drain button, so the SCR and latch_assert alwa... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| strike_counter.R008 | assertion | active | CLEAN_RUN_W: fault-free switching cycle counter width; | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R009 | assertion | active | STRIKE_W: width of the strike level bus, must match hiccup_timer | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R010 | assertion | active | synchronised raw PWM, for the cycle boundary | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R011 | assertion | active | high only while the supervisor is in S_HICCUP | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R012 | assertion | active | high only while the supervisor is in S_RUN | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R013 | assertion | active | running fault window exceeded | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R014 | assertion | active | MAX_STRIKES: hiccup entries permitted before latch assertion | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R015 | assertion | active | How many cycles no strikes | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R016 | assertion | active | strikes accumulated, sets the cool-down | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.R017 | assertion | active | MAX_STRIKES reached, trip the latch | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| strike_counter.D001 | assertion | active | pwm_sync_d, the stored half of the cycle-boundary detector, holds the value pwm_sync ha... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (10/0) | 0 (0) | - (100%) | - (-) |
| strike_counter.D002 | assertion | active | The DUT's clean-run count equals the checker's own count of pwm_sync falling edges seen... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (50/23) | 0 (0) | - (100%) | - (-) |
| strike_counter.D003 | assertion | active | The clean-run count changes only on the clock after a pwm_sync falling edge (a counted ... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (12/0) | 0 (0) | - (100%) | - (-) |
| strike_counter.D004 | assertion | active | The clean-run count only holds, adds one on a counted cycle, or clears to zero on a str... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (7/0) | 0 (0) | - (100%) | - (-) |

## Requirement detail

### strike_counter.R001

`description` - functional, verify by assertion (shadow status modelled)

> Counts hiccup retries and gives up after MAX_STRIKES.

Aliases: `shadow:2026-12-21_shadow_model_3:C1`, `shadow:2026-12-17_shadow_model_3:C1`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R002

`description` - functional, verify by assertion (shadow status modelled)

> Each entry into the hiccup state is one strike; the strike level sets the cool-down interval in hiccup_timer, and reaching MAX_STRIKES asserts latch_assert to trip the SCR protection latch.

Aliases: `shadow:2026-12-21_shadow_model_3:C2`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R003

`description` - functional, verify by assertion (shadow status modelled)

> A sustained fault-free period in S_RUN clears the count, so unrelated transients separated in time cannot accumulate into a permanent shutdown.

Aliases: `shadow:2026-12-21_shadow_model_3:C3`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R004

`description` - functional, verify by assertion (shadow status modelled)

> The clean run counts pwm_sync falling edges from the first clock of a fault-free stretch in S_RUN (run_active high, window_trip low), so the partial first cycle counts (intended); the strikes clear once it equals clean_run_target.

Aliases: `shadow:2026-12-21_shadow_model_3:C4`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R005

`description` - functional, verify by assertion (shadow status modelled)

> clean_run_target changes only in S_OFF (reg_file), where run_active is low and the count is held at 0, so the equality compare can never be passed over.

Aliases: `shadow:2026-12-21_shadow_model_3:C5`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R006

`description` - functional, verify by assertion (shadow status modelled)

> latch_assert is set-only: once high it stays high until rst_n.

Aliases: `shadow:2026-12-21_shadow_model_3:C6`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R007

`description` - functional, verify by cross_module (shadow not_modelled: Board wiring of the pin; at this module's ports it is C6's clear by rst_n.)

> rst_n_pin is wired to the latch's manual drain button, so the SCR and latch_assert always clear together.

Aliases: `shadow:2026-12-21_shadow_model_3:C7`

### strike_counter.R008

`param:CLEAN_RUN_W` - parameter, verify by assertion (shadow status modelled)

> CLEAN_RUN_W: fault-free switching cycle counter width;

Aliases: `shadow:2026-12-21_shadow_model_3:C8`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R009

`param:STRIKE_W` - parameter, verify by assertion (shadow status modelled)

> STRIKE_W: width of the strike level bus, must match hiccup_timer

Aliases: `shadow:2026-12-21_shadow_model_3:C9`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R010

`port:pwm_sync` - interface, verify by assertion (shadow status modelled)

> synchronised raw PWM, for the cycle boundary

Aliases: `shadow:2026-12-21_shadow_model_3:C10`, `shadow:2026-12-17_shadow_model_3:C7`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R011

`port:hiccup_active` - interface, verify by assertion (shadow status modelled)

> high only while the supervisor is in S_HICCUP

Aliases: `shadow:2026-12-21_shadow_model_3:C11`, `shadow:2026-12-17_shadow_model_3:C10`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R012

`port:run_active` - interface, verify by assertion (shadow status modelled)

> high only while the supervisor is in S_RUN

Aliases: `shadow:2026-12-21_shadow_model_3:C12`, `shadow:2026-12-17_shadow_model_3:C11`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R013

`port:window_trip` - interface, verify by assertion (shadow status modelled)

> running fault window exceeded

Aliases: `shadow:2026-12-21_shadow_model_3:C13`, `shadow:2026-12-17_shadow_model_3:C12`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R014

`port:max_strikes` - interface, verify by assertion (shadow status modelled)

> MAX_STRIKES: hiccup entries permitted before latch assertion

Aliases: `shadow:2026-12-21_shadow_model_3:C14`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R015

`port:clean_run_target` - interface, verify by assertion (shadow status modelled)

> How many cycles no strikes

Aliases: `shadow:2026-12-21_shadow_model_3:C15`, `shadow:2026-12-17_shadow_model_3:C14`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R016

`port:strike_level` - interface, verify by assertion (shadow status modelled)

> strikes accumulated, sets the cool-down

Aliases: `shadow:2026-12-21_shadow_model_3:C16`, `shadow:2026-12-17_shadow_model_3:C15`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.R017

`port:latch_assert` - interface, verify by assertion (shadow status modelled)

> MAX_STRIKES reached, trip the latch

Aliases: `shadow:2026-12-21_shadow_model_3:C17`, `shadow:2026-12-17_shadow_model_3:C16`
Shadow model: 2026-12-21_shadow_model_3 - modelled; contract at c770798; 4 seeds x 4000 clocks, 31182 values compared; 0 divergences

### strike_counter.D001

`mined:2026-12-20_mine_traces_9:M4` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> pwm_sync_d, the stored half of the cycle-boundary detector, holds the value pwm_sync had on the previous clock on every clock out of reset, in every supervisor state. A copy that froze outside S_RUN, or lagged, would start a run comparing against a stale level and add or drop a clean cycle; group 12 checks only its reset value. Trace mining found the relation on every counted clock pair of eight traces (648,760).

Aliases: `mined:2026-12-20_mine_traces_9:M4`
Assertions (imported, unconfirmed unless marked): `strike_counter_sva:a_pwm_sync_d_is_last_pwm_sync`
Covers: `strike_counter_sva:c_pwm_sync_d_is_last_pwm_sync` 45056
Tests: tb:strike_counter_tb; through kills: 0 cocotb tests

### strike_counter.D002

`mined:2026-12-20_mine_traces_9:M5` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The DUT's clean-run count equals the checker's own count of pwm_sync falling edges seen in S_RUN with no window_trip, cleared on either break and held at clean_run_target, on every clock. This checks the cycle-boundary pulse pwm_fall and the counter it drives, which the strike groups see only on the clock a clean run completes with strikes held: a spurious or missing boundary, a boundary that wins over the streak break, or a count that does not hold at its target fails here at once. Restated from the trace-mined pwm_fall == $fell(pwm_sync) (648,760 clock pairs), which has no checker port.

Aliases: `mined:2026-12-20_mine_traces_9:M5`
Assertions (imported, unconfirmed unless marked): `strike_counter_sva:a_clean_counter_matches_model`
Covers: `strike_counter_sva:c_clean_counter_matches_model` 45000
Tests: tb:strike_counter_tb; through kills: 0 cocotb tests

### strike_counter.D003

`mined:2026-12-20_mine_traces_9:M17` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The clean-run count changes only on the clock after a pwm_sync falling edge (a counted cycle) or after a streak break (run_active low or window_trip high, which clear it). A count that moved with no boundary, counted clocks, or stepped on its own would forgive strikes on a run that was not clean. Trace mining found every one of 10,395 changes of the count within a clock of an input change.

Aliases: `mined:2026-12-20_mine_traces_9:M17`
Assertions (imported, unconfirmed unless marked): `strike_counter_sva:a_clean_counter_moves_on_cause`
Covers: `strike_counter_sva:c_clean_counter_moves_on_cause` 45052
Tests: tb:strike_counter_tb; through kills: 0 cocotb tests

### strike_counter.D004

`mined:2026-12-20_mine_traces_9:M19` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The clean-run count only holds, adds one on a counted cycle, or clears to zero on a streak break; it never loads, skips or counts down. A step of more than one would forgive strikes early. Trace mining found 8,916 increments and 1,479 clears and no other step over eight traces.

Aliases: `mined:2026-12-20_mine_traces_9:M19`
Assertions (imported, unconfirmed unless marked): `strike_counter_sva:a_clean_counter_steps`
Covers: `strike_counter_sva:c_clean_counter_steps` 45052
Tests: tb:strike_counter_tb; through kills: 0 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_clean_counter_matches_model` | assertion | trace_mined |  | 50 |  (strike_counter.D002) |
| `a_clean_counter_moves_on_cause` | assertion | trace_mined |  | 12 |  (strike_counter.D003) |
| `a_clean_counter_steps` | assertion | trace_mined |  | 7 |  (strike_counter.D004) |
| `a_clean_run_clears` | assertion | handwritten |  | 37 | **none** |
| `a_clear_earned` | assertion | handwritten |  | 45 | **none** |
| `a_clear_exactly_when_due` | assertion | trace_mined |  | 68 | **none** |
| `a_contract_inputs_legal` | assertion | handwritten |  | 0 | **none** |
| `a_contract_states_exclusive` | assertion | handwritten |  | 2 | **none** |
| `a_contract_target_stable` | assertion | handwritten |  | 0 | **none** |
| `a_entry_after_release` | assertion | gap_closure |  | 24 | **none** |
| `a_forgiven_despite_trip` | assertion | gap_closure |  | 30 | **none** |
| `a_last_strike_trips` | assertion | handwritten |  | 20 | **none** |
| `a_latch_earned` | assertion | handwritten |  | 26 | **none** |
| `a_latch_held` | assertion | handwritten |  | 1 | **none** |
| `a_latch_survives_clean_run` | assertion | gap_closure |  | 1 | **none** |
| `a_level_moves_by_known_path` | assertion | handwritten |  | 53 | **none** |
| `a_level_moves_by_rtl_path` | assertion | trace_mined |  | 51 | **none** |
| `a_pwm_sync_d_is_last_pwm_sync` | assertion | trace_mined |  | 10 |  (strike_counter.D001) |
| `a_reset_clears` | assertion | handwritten |  | 7 | **none** |
| `a_reset_clears_internals` | assertion | gap_closure |  | 8 | **none** |
| `a_reset_values_after_pulse` | assertion | trace_mined |  | 15 | **none** |
| `a_strike_per_entry` | assertion | handwritten |  | 28 | **none** |
| `c_clean_counter_matches_model` | cover | trace_mined | 45000 |  |  (strike_counter.D002) |
| `c_clean_counter_moves_on_cause` | cover | trace_mined | 45052 |  |  (strike_counter.D003) |
| `c_clean_counter_steps` | cover | trace_mined | 45052 |  |  (strike_counter.D004) |
| `c_clean_run_clears` | cover | handwritten | 6 |  | **none** |
| `c_clear_earned` | cover | handwritten | 6 |  | **none** |
| `c_clear_exactly_when_due` | cover | trace_mined | 6 |  | **none** |
| `c_due_with_run_fallen` | cover | trace_mined | 5 |  | **none** |
| `c_entry_after_release` | cover | gap_closure | 2 |  | **none** |
| `c_entry_beats_clear` | cover | handwritten | 1 |  | **none** |
| `c_forgiven_despite_trip` | cover | gap_closure | 1 |  | **none** |
| `c_last_strike_trips` | cover | handwritten | 6 |  | **none** |
| `c_latch_at_max1` | cover | handwritten | 2 |  | **none** |
| `c_latch_at_max2` | cover | handwritten | 1 |  | **none** |
| `c_latch_at_max3` | cover | handwritten | 3 |  | **none** |
| `c_latch_held` | cover | handwritten | 66 |  | **none** |
| `c_latch_survives_clean_run` | cover | gap_closure | 1 |  | **none** |
| `c_level_cleared` | cover | handwritten | 6 |  | **none** |
| `c_level_cleared_rtl_path` | cover | trace_mined | 6 |  | **none** |
| `c_level_up` | cover | handwritten | 30 |  | **none** |
| `c_level_up_rtl_path` | cover | trace_mined | 30 |  | **none** |
| `c_pwm_sync_d_is_last_pwm_sync` | cover | trace_mined | 45056 |  |  (strike_counter.D001) |
| `c_reset_after_pwm_high` | cover | gap_closure | 1 |  | **none** |
| `c_reset_clears` | cover | handwritten | 42 |  | **none** |
| `c_reset_clears_internals` | cover | gap_closure | 42 |  | **none** |
| `c_reset_mid_streak` | cover | handwritten | 3 |  | **none** |
| `c_reset_values_after_pulse` | cover | trace_mined | 14 |  | **none** |
| `c_static_pwm_in_run` | cover | handwritten | 40 |  | **none** |
| `c_streak_broken_by_exit` | cover | handwritten | 8 |  | **none** |
| `c_streak_broken_by_trip` | cover | handwritten | 2 |  | **none** |
| `c_strike_per_entry` | cover | handwritten | 30 |  | **none** |
| `c_strikes_above_max` | cover | handwritten | 4 |  | **none** |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `strike_counter.142.AIM.22` | accepted | **none** |
| `strike_counter.150.AIM.28` | accepted | **none** |
| `strike_counter.188.AIM.18` | accepted | **none** |
| `strike_counter.196.AIM.25` | accepted | **none** |
| `strike_counter.82.AIM.19` | accepted | **none** |
