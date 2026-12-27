# pwm_mask

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_12 (11 clauses); 3 mine_traces runs (4 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- shadow model: 2026-12-21_shadow_model_12 (contract at fdc80f0): rtl-systemverilog/protect/pwm_mask.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| pwm_mask.R001 | assertion | active | Per-cycle on-time limiter. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.R002 | assertion | active | Counts clk ticks for the duration of each incoming PWM pulse and truncates that pulse o... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.R003 | assertion | active | re-arming on the low phase of the next switching cycle. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.R004 | assertion | active | The block can only shorten a pulse, never extend one, so the analog modulator keeps con... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.R005 | assertion | active | Enforced on-time is max_on_counts + 1 clk. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.R006 | assertion | active | pulse_allowed is decided from the pre-edge run_counter, so it clears one clock after th... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.R007 | none | active | Fixed offset, measured, not an error — account for it when setting MIN_ON_COUNTS / MAX_... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pwm_mask.R008 | static | active | ON_TIME_W: width of the on-time ceiling bus, must match soft_start | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pwm_mask.R009 | assertion | active | synchronised raw PWM from the analog modulator | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.R010 | assertion | active | on-time ceiling count from soft_start | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.R011 | assertion | active | truncated PWM to the gate driver | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| pwm_mask.D001 | assertion | active | The on-time count only holds, adds one on a high clock below the ceiling, or clears to ... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (8/4) | 0 (0) | - (100%) | - (-) |
| pwm_mask.D002 | assertion | active | Once the on-time count has reached the ceiling - or a ceiling lowered mid-pulse has dro... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (7/0) | 0 (0) | - (100%) | - (-) |
| pwm_mask.D003 | assertion | active | The envelope's lower bound, over the ports: pulse_allowed is the register of (pwm_sync ... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (18/17) | 0 (0) | - (100%) | - (-) |
| pwm_mask.D004 | assertion | active | The on-time count moves only in two ways: it clears in the low phase, and it adds one o... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (10/3) | 0 (0) | - (100%) | - (-) |

## Requirement detail

### pwm_mask.R001

`description` - functional, verify by assertion (shadow status modelled)

> Per-cycle on-time limiter.

Aliases: `shadow:2026-12-21_shadow_model_12:C1`, `shadow:2026-12-17_shadow_model_5:C1`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.R002

`description` - functional, verify by assertion (shadow status modelled)

> Counts clk ticks for the duration of each incoming PWM pulse and truncates that pulse once the count reaches max_on_counts,

Aliases: `shadow:2026-12-21_shadow_model_12:C2`, `shadow:2026-12-17_shadow_model_5:C2`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.R003

`description` - functional, verify by assertion (shadow status modelled)

> re-arming on the low phase of the next switching cycle.

Aliases: `shadow:2026-12-21_shadow_model_12:C3`, `shadow:2026-12-17_shadow_model_5:C3`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.R004

`description` - functional, verify by assertion (shadow status modelled)

> The block can only shorten a pulse, never extend one, so the analog modulator keeps control whenever it commands less than the ceiling.

Aliases: `shadow:2026-12-21_shadow_model_12:C4`, `shadow:2026-12-17_shadow_model_5:C4`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.R005

`description` - functional, verify by assertion (shadow status modelled)

> Enforced on-time is max_on_counts + 1 clk.

Aliases: `shadow:2026-12-21_shadow_model_12:C5`, `shadow:2026-12-17_shadow_model_5:C5`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.R006

`description` - functional, verify by assertion (shadow status modelled)

> pulse_allowed is decided from the pre-edge run_counter, so it clears one clock after the ceiling is reached.

Aliases: `shadow:2026-12-21_shadow_model_12:C6`, `shadow:2026-12-17_shadow_model_5:C6`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.R007

`description` - informative, verify by none (shadow not_modelled: Advice to the designer of soft_start; nothing further at these ports beyond C5.)

> Fixed offset, measured, not an error — account for it when setting MIN_ON_COUNTS / MAX_ON_COUNTS in soft_start.

Aliases: `shadow:2026-12-21_shadow_model_12:C7`, `shadow:2026-12-17_shadow_model_5:C7`

### pwm_mask.R008

`param:ON_TIME_W` - parameter, verify by static (shadow not_modelled: An elaboration fact; the profile keeps max_on_counts well inside the bus.)

> ON_TIME_W: width of the on-time ceiling bus, must match soft_start

Aliases: `shadow:2026-12-21_shadow_model_12:C8`, `shadow:2026-12-17_shadow_model_5:C8`

### pwm_mask.R009

`port:pwm_sync` - interface, verify by assertion (shadow status modelled)

> synchronised raw PWM from the analog modulator

Aliases: `shadow:2026-12-21_shadow_model_12:C9`, `shadow:2026-12-17_shadow_model_5:C9`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.R010

`port:max_on_counts` - interface, verify by assertion (shadow status modelled)

> on-time ceiling count from soft_start

Aliases: `shadow:2026-12-21_shadow_model_12:C10`, `shadow:2026-12-17_shadow_model_5:C10`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.R011

`port:pwm_out` - interface, verify by assertion (shadow status modelled)

> truncated PWM to the gate driver

Aliases: `shadow:2026-12-21_shadow_model_12:C11`, `shadow:2026-12-17_shadow_model_5:C11`
Shadow model: 2026-12-21_shadow_model_12 - modelled; contract at fdc80f0; 4 seeds x 4000 clocks, 15649 values compared; 0 divergences

### pwm_mask.D001

`mined:2026-12-20_mine_traces_11:M9` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The on-time count only holds, adds one on a high clock below the ceiling, or clears to zero in the low phase; it never loads, jumps or counts down. A count that skipped ahead would cut a pulse early and one pulled back would let it run late. Trace mining found 37,567 increments and 4,689 clears and no other step over four traces.

Aliases: `mined:2026-12-20_mine_traces_11:M9`
Assertions (imported, unconfirmed unless marked): `pwm_mask_sva:a_run_counter_steps`
Covers: `pwm_mask_sva:c_run_counter_steps` 159
Tests: tb:pwm_mask_tb; through kills: 0 cocotb tests

### pwm_mask.D002

`mined:2026-12-20_mine_traces_11:M10` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> Once the on-time count has reached the ceiling - or a ceiling lowered mid-pulse has dropped below it - it holds until the low phase clears it: it neither counts on (and wraps, which could re-open the envelope on a stuck-high input) nor is pulled to the new ceiling. Restated from the trace-mined saturation of run_counter at 96, the testbench's largest ceiling, over max_on_counts. The cover is the lowered-ceiling case.

Aliases: `mined:2026-12-20_mine_traces_11:M10`
Assertions (imported, unconfirmed unless marked): `pwm_mask_sva:a_run_counter_holds_at_ceiling`
Covers: `pwm_mask_sva:c_run_counter_holds_at_ceiling` 6
Tests: tb:pwm_mask_tb; through kills: 0 cocotb tests

### pwm_mask.D003

`mined:2026-12-21_mine_traces_12:M8` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The envelope's lower bound, over the ports: pulse_allowed is the register of (pwm_sync low, or the on-time count below the ceiling) from the clock before, and pwm_out is the register of pwm_sync and pulse_allowed. So a high pwm_sync with that condition true on the clock before reaches pwm_out on the next edge. This covers the clock the count reaches the ceiling - the +1 of the documented max_on_counts + 1 on-time - also when the ceiling was moved in mid-pulse or is 0, which group 5 and gap group 2 leave out. The cover is that last passed clock.

Aliases: `mined:2026-12-21_mine_traces_12:M8`
Assertions (imported, unconfirmed unless marked): `pwm_mask_sva:a_pwm_out_follows_envelope`
Covers: `pwm_mask_sva:c_pwm_out_follows_envelope` 9
Tests: tb:pwm_mask_tb; through kills: 0 cocotb tests

### pwm_mask.D004

`mined:2026-12-21_mine_traces_26:M6` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The on-time count moves only in two ways: it clears in the low phase, and it adds one on a high clock below the ceiling. Once a pulse has reached the ceiling - or a ceiling lowered mid-pulse has dropped below the count - the count holds until pwm_sync goes low; it neither restarts from zero nor moves while pwm_sync stays high, so the envelope cannot re-open within the pulse. Group 8 accepts a clear from the ceiling, which is right for the low phase but not while the pulse continues. The cover is the step that reaches the ceiling.

Aliases: `mined:2026-12-21_mine_traces_26:M6`
Assertions (imported, unconfirmed unless marked): `pwm_mask_sva:a_run_counter_moves_only_below_ceiling`
Covers: `pwm_mask_sva:c_run_counter_moves_only_below_ceiling` 9
Tests: tb:pwm_mask_tb; through kills: 0 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_counter_0_in_low_phase` | assertion | handwritten |  | 9 | **none** |
| `a_gc1_reset_clears_counter` | assertion | gap_closure |  | 5 | **none** |
| `a_gc1_reset_rearms_pulse` | assertion | gap_closure |  | 9 | **none** |
| `a_gc2_pulse_cut_after_ceiling` | assertion | gap_closure |  | 16 | **none** |
| `a_gc2_pulse_passes_to_ceiling` | assertion | gap_closure |  | 31 | **none** |
| `a_gc3_lowered_ceiling_cuts` | assertion | gap_closure |  | 14 | **none** |
| `a_gc4_stuck_high_stays_cut` | assertion | gap_closure |  | 19 | **none** |
| `a_long_pulses_truncated` | assertion | handwritten |  | 11 | **none** |
| `a_mask_doesnt_produce_pwm` | assertion | handwritten |  | 6 | **none** |
| `a_pwm_out_cannot_go_back_up_once_truncated` | assertion | handwritten |  | 13 | **none** |
| `a_pwm_out_follows_envelope` | assertion | trace_mined |  | 18 |  (pwm_mask.D003) |
| `a_pwm_out_follows_envelope_across_reset` | assertion | trace_mined |  | 18 | **none** |
| `a_pwm_out_low_on_reset` | assertion | handwritten |  | 4 | **none** |
| `a_reset_values_after_pulse` | assertion | trace_mined |  | 11 | **none** |
| `a_run_counter_holds_at_ceiling` | assertion | trace_mined |  | 7 |  (pwm_mask.D002) |
| `a_run_counter_moves_only_below_ceiling` | assertion | trace_mined |  | 10 |  (pwm_mask.D004) |
| `a_run_counter_steps` | assertion | trace_mined |  | 8 |  (pwm_mask.D001) |
| `a_short_pulses_pass` | assertion | handwritten |  | 21 | **none** |
| `a_short_pulses_pass_across_reset` | assertion | trace_mined |  | 20 | **none** |
| `c_counter_0_in_low_phase` | cover | handwritten | 45 |  | **none** |
| `c_gc1_reset_clears_counter` | cover | gap_closure | 7 |  | **none** |
| `c_gc1_reset_mid_pulse` | cover | gap_closure | 2 |  | **none** |
| `c_gc1_reset_rearms_pulse` | cover | gap_closure | 2 |  | **none** |
| `c_gc2_last_passed_clock` | cover | gap_closure | 8 |  | **none** |
| `c_gc2_pulse_cut_after_ceiling` | cover | gap_closure | 7 |  | **none** |
| `c_gc2_pulse_passes_to_ceiling` | cover | gap_closure | 167 |  | **none** |
| `c_gc3_lowered_ceiling_cuts` | cover | gap_closure | 1 |  | **none** |
| `c_gc4_stuck_high_stays_cut` | cover | gap_closure | 8 |  | **none** |
| `c_long_pulses_truncated` | cover | handwritten | 80 |  | **none** |
| `c_mask_doesnt_produce_pwm` | cover | handwritten | 168 |  | **none** |
| `c_pwm_out_cannot_go_back_up_once_truncated` | cover | handwritten | 65 |  | **none** |
| `c_pwm_out_follows_envelope` | cover | trace_mined | 9 |  |  (pwm_mask.D003) |
| `c_pwm_out_follows_envelope_across_reset` | cover | trace_mined | 9 |  | **none** |
| `c_pwm_out_low_on_reset` | cover | handwritten | 9 |  | **none** |
| `c_reset_values_after_pulse` | cover | trace_mined | 3 |  | **none** |
| `c_run_counter_holds_at_ceiling` | cover | trace_mined | 6 |  |  (pwm_mask.D002) |
| `c_run_counter_moves_only_below_ceiling` | cover | trace_mined | 9 |  |  (pwm_mask.D004) |
| `c_run_counter_steps` | cover | trace_mined | 159 |  |  (pwm_mask.D001) |
| `c_short_pulses_pass` | cover | handwritten | 160 |  | **none** |
| `c_short_pulses_pass_across_reset` | cover | trace_mined | 158 |  | **none** |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `pwm_mask.106.AIM.6` | accepted | **none** |
| `pwm_mask.88.AIM.9` | accepted | **none** |
| `pwm_mask.91.SDL.1` | accepted | **none** |
