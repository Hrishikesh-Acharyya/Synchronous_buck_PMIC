# pmic_top

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-17_expand_checkers_8 (21 clauses); 1 mine_traces runs (7 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

**Stale inputs:**

- expand_checkers: 2026-12-17_expand_checkers_8 (contract at a7e630f): sva/top/pmic_top_sva.sv changed since
- mutation: newest mutation run at e5eacd6 (2026-12-16): sva/top/pmic_top_sva.sv changed since

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| pmic_top.R001 | assertion | active | Instantiates the reset synchroniser and one input synchroniser per asynchronous pin, th... | 0 (5) | 0/0 (14/14) | 0 (10) | 0/0 (2/1) | 0 (0) | - (100%) | - (-) |
| pmic_top.R002 | static | active | All clock domain crossing lives here: every signal from the analog side is comparator o... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R003 | static | active | Each asynchronous input is synchronised once and the result distributed. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R004 | assertion | active | OTP, UVLO, latch_stat and the enable switch pass through input_debounce between the syn... | 0 (1) | 0/0 (9/9) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R005 | assertion | active | CP_trig does not: fault_arbiter's rolling window already provides the duration filter. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R006 | assertion | active | PGOOD_comp does not either: pgood_gen's deassert is immediate by design so the rail han... | 0 (1) | 0/0 (2/2) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R007 | static | active | TELEMETRY_EN selects the host-facing blocks in or out: SPI slave, register file, fault ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R008 | untestable | active | With it 0 the control path runs on the package defaults - the same values reg_file rese... | 0 (1) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R009 | static | active | The Silicluster submission is the enabled build; the disabled build only costs the tele... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R010 | static | active | TELEMETRY_EN: 1 builds the SPI host interface, register file, fault log, timestamp and ... | 0 (1) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R011 | assertion | active | asynchronous external reset, active low | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R012 | assertion | active | masked PWM to the LM5106 IN pin | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R013 | assertion | active | LM5106 enable driven by the supervisor FSM | 0 (2) | 0/0 (9/9) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R014 | assertion | active | supply changeover and telemetry | 0 (2) | 0/0 (2/2) | 0 (2) | 0/0 (1/0) | 0 (0) | - (100%) | - (-) |
| pmic_top.R015 | cross_module | active | CPLD-driven trip into the shared latch | 0 (2) | 0/0 (10/10) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R016 | assertion | active | NPN drive for the housekeeping rail changeover | 0 (1) | 0/0 (2/2) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R017 | scoreboard | active | running, no fault present | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R018 | scoreboard | active | output rail in regulation | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R019 | scoreboard | active | latched trip (solid) or strikes outstanding (blink) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R020 | scoreboard | active | over-temperature | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.R021 | scoreboard | active | input undervoltage | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.D001 | assertion | active | The gate-driver enable is high only after the debounced switch has been on for at least... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.D002 | assertion | active | The supervisor is in one state at a time: in S_RUN the S_SS and S_HICCUP decodes are low. | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.D003 | assertion | active | In S_HICCUP the S_SS and S_RUN decodes are low. | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.D004 | assertion | active | One clock after the debounced enable switch reads off, the supervisor is in S_OFF: S_OF... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.D005 | assertion | active | Losing the switch or the host enable, or any live hard fault (OTP, UVLO, the latch read... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.D006 | assertion | active | PGOOD never rises on the first clock of S_RUN, nor on any clock after the supervisor wa... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| pmic_top.D007 | assertion | active | While the converter is enabled in S_RUN, the previous clock was in S_SS or S_RUN with e... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |

## Requirement detail

### pmic_top.R001

`description` - functional, verify by assertion (expand_checkers status already_checked)

> Instantiates the reset synchroniser and one input synchroniser per asynchronous pin, then wires the supervisor FSM to the soft-start ramp, per-cycle PWM mask, rolling fault window, hiccup cool-down, strike counter and power-good generator.

Aliases: `expand:2026-12-17_expand_checkers_8:C1`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_en_gated_by_faults`, `pmic_top_sva:a_en_only_switching_states`, `pmic_top_sva:a_pgood_only_running`, `pmic_top_sva:a_pwm_only_when_modulator`, `pmic_top_sva:a_reset_safe`
Covers: `pmic_top_sva:c_en_in_run` 68274634, `pmic_top_sva:c_en_in_ss` 5110290, `pmic_top_sva:c_hiccup` 80, `pmic_top_sva:c_host_off_stops` 37, `pmic_top_sva:c_latch_out_rises` 19, `pmic_top_sva:c_latch_stat_stops` 6, `pmic_top_sva:c_otp_stops` 48, `pmic_top_sva:c_pgood` 34860939, `pmic_top_sva:c_pgood_left_run` 26, `pmic_top_sva:c_pwm_passed` 28467580, `pmic_top_sva:c_pwm_truncated` 6677, `pmic_top_sva:c_reset` 2175, `pmic_top_sva:c_switch_off_stops` 12, `pmic_top_sva:c_uvlo_stops` 6
Tests: suite:pmic_top_cocotb; through kills: 9 cocotb tests

### pmic_top.R002

`description` - functional, verify by static (expand_checkers status static)

> All clock domain crossing lives here: every signal from the analog side is comparator output with no relation to clk, and no submodule sees a raw pin.

Aliases: `expand:2026-12-17_expand_checkers_8:C2`

### pmic_top.R003

`description` - functional, verify by static (expand_checkers status static)

> Each asynchronous input is synchronised once and the result distributed.

Aliases: `expand:2026-12-17_expand_checkers_8:C3`

### pmic_top.R004

`description` - functional, verify by assertion (expand_checkers status needs_dut_port)

> OTP, UVLO, latch_stat and the enable switch pass through input_debounce between the synchroniser and the supervisor.

Aliases: `expand:2026-12-17_expand_checkers_8:C4`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_en_gated_by_faults`
Covers: `pmic_top_sva:c_en_in_run` 68274634, `pmic_top_sva:c_en_in_ss` 5110290, `pmic_top_sva:c_hiccup` 80, `pmic_top_sva:c_host_off_stops` 37, `pmic_top_sva:c_latch_out_rises` 19, `pmic_top_sva:c_latch_stat_stops` 6, `pmic_top_sva:c_otp_stops` 48, `pmic_top_sva:c_switch_off_stops` 12, `pmic_top_sva:c_uvlo_stops` 6
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.R005

`description` - functional, verify by assertion (expand_checkers status needs_dut_port)

> CP_trig does not: fault_arbiter's rolling window already provides the duration filter.

Aliases: `expand:2026-12-17_expand_checkers_8:C5`

### pmic_top.R006

`description` - functional, verify by assertion (expand_checkers status needs_dut_port)

> PGOOD_comp does not either: pgood_gen's deassert is immediate by design so the rail hands back before the output collapses.

Aliases: `expand:2026-12-17_expand_checkers_8:C6`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_switch_supply_is_pgood`
Covers: `pmic_top_sva:c_pgood` 34860939, `pmic_top_sva:c_pgood_left_run` 26
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.R007

`description` - functional, verify by static (expand_checkers status static)

> TELEMETRY_EN selects the host-facing blocks in or out: SPI slave, register file, fault log, timestamp and PWM statistics, with the SPI line synchronisers and filters that exist only for them.

Aliases: `expand:2026-12-17_expand_checkers_8:C7`

### pmic_top.R008

`description` - functional, verify by untestable (expand_checkers status untestable)

> With it 0 the control path runs on the package defaults - the same values reg_file resets to - so a disabled build behaves exactly as an enabled one the host never writes.

Aliases: `expand:2026-12-17_expand_checkers_8:C8`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_miso_silent_without_telemetry`

### pmic_top.R009

`description` - functional, verify by static (expand_checkers status static)

> The Silicluster submission is the enabled build; the disabled build only costs the telemetry.

Aliases: `expand:2026-12-17_expand_checkers_8:C9`

### pmic_top.R010

`param:TELEMETRY_EN` - parameter, verify by static (expand_checkers status static)

> TELEMETRY_EN: 1 builds the SPI host interface, register file, fault log, timestamp and PWM statistics; 0 leaves them out and ties the control values to their package defaults. A generate condition, so sv2v and synthesis see only one configuration.

Aliases: `expand:2026-12-17_expand_checkers_8:C10`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_miso_silent_without_telemetry`

### pmic_top.R011

`port:rst_n_pin` - interface, verify by assertion (expand_checkers status already_checked)

> asynchronous external reset, active low

Aliases: `expand:2026-12-17_expand_checkers_8:C11`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_reset_safe`
Covers: `pmic_top_sva:c_reset` 2175
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.R012

`port:PWM_out` - interface, verify by assertion (expand_checkers status added)

> masked PWM to the LM5106 IN pin

Aliases: `expand:2026-12-17_expand_checkers_8:C12`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_pwm_on_time_capped`
Covers: `pmic_top_sva:c_pwm_on_time_capped` 4755
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.R013

`port:En` - interface, verify by assertion (expand_checkers status already_checked)

> LM5106 enable driven by the supervisor FSM

Aliases: `expand:2026-12-17_expand_checkers_8:C13`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_en_gated_by_faults`, `pmic_top_sva:a_en_only_switching_states`
Covers: `pmic_top_sva:c_en_in_run` 68274634, `pmic_top_sva:c_en_in_ss` 5110290, `pmic_top_sva:c_hiccup` 80, `pmic_top_sva:c_host_off_stops` 37, `pmic_top_sva:c_latch_out_rises` 19, `pmic_top_sva:c_latch_stat_stops` 6, `pmic_top_sva:c_otp_stops` 48, `pmic_top_sva:c_switch_off_stops` 12, `pmic_top_sva:c_uvlo_stops` 6
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.R014

`port:PGOOD` - interface, verify by assertion (expand_checkers status already_checked)

> supply changeover and telemetry

Aliases: `expand:2026-12-17_expand_checkers_8:C14`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_pgood_only_running`, `pmic_top_sva:a_switch_supply_is_pgood`
Covers: `pmic_top_sva:c_pgood` 34860939, `pmic_top_sva:c_pgood_left_run` 26
Tests: suite:pmic_top_cocotb; through kills: 1 cocotb tests

### pmic_top.R015

`port:latch_out` - interface, verify by cross_module (expand_checkers status cross_module)

> CPLD-driven trip into the shared latch

Aliases: `expand:2026-12-17_expand_checkers_8:C15`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_en_gated_by_faults`, `pmic_top_sva:a_reset_safe`
Covers: `pmic_top_sva:c_en_in_run` 68274634, `pmic_top_sva:c_en_in_ss` 5110290, `pmic_top_sva:c_hiccup` 80, `pmic_top_sva:c_host_off_stops` 37, `pmic_top_sva:c_latch_out_rises` 19, `pmic_top_sva:c_latch_stat_stops` 6, `pmic_top_sva:c_otp_stops` 48, `pmic_top_sva:c_reset` 2175, `pmic_top_sva:c_switch_off_stops` 12, `pmic_top_sva:c_uvlo_stops` 6
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.R016

`port:switch_supply` - interface, verify by assertion (expand_checkers status already_checked)

> NPN drive for the housekeeping rail changeover

Aliases: `expand:2026-12-17_expand_checkers_8:C16`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_switch_supply_is_pgood`
Covers: `pmic_top_sva:c_pgood` 34860939, `pmic_top_sva:c_pgood_left_run` 26
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.R017

`port:Green_LED` - interface, verify by scoreboard (expand_checkers status scoreboard)

> running, no fault present

Aliases: `expand:2026-12-17_expand_checkers_8:C17`

### pmic_top.R018

`port:pgood_LED` - interface, verify by scoreboard (expand_checkers status scoreboard)

> output rail in regulation

Aliases: `expand:2026-12-17_expand_checkers_8:C18`

### pmic_top.R019

`port:Red_LED1` - interface, verify by scoreboard (expand_checkers status scoreboard)

> latched trip (solid) or strikes outstanding (blink)

Aliases: `expand:2026-12-17_expand_checkers_8:C19`

### pmic_top.R020

`port:Red_LED2` - interface, verify by scoreboard (expand_checkers status scoreboard)

> over-temperature

Aliases: `expand:2026-12-17_expand_checkers_8:C20`

### pmic_top.R021

`port:Red_LED3` - interface, verify by scoreboard (expand_checkers status scoreboard)

> input undervoltage

Aliases: `expand:2026-12-17_expand_checkers_8:C21`

### pmic_top.D001

`mined:2026-12-23_mine_traces_3:M170` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The gate-driver enable is high only after the debounced switch has been on for at least one clock: a switch-off reaches the supervisor's state on the next clock, and S_OFF holds En low.

Aliases: `mined:2026-12-23_mine_traces_3:M170`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_en_needs_switch_last_clock`
Covers: `pmic_top_sva:c_en_needs_switch_last_clock` 73384924
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.D002

`mined:2026-12-23_mine_traces_3:M198` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The supervisor is in one state at a time: in S_RUN the S_SS and S_HICCUP decodes are low.

Aliases: `mined:2026-12-23_mine_traces_3:M198`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_run_decode_exclusive`
Covers: `pmic_top_sva:c_run_decode_exclusive` 68274726
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.D003

`mined:2026-12-23_mine_traces_3:M203` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> In S_HICCUP the S_SS and S_RUN decodes are low.

Aliases: `mined:2026-12-23_mine_traces_3:M203`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_hiccup_decode_exclusive`
Covers: `pmic_top_sva:c_hiccup_decode_exclusive` 13234240
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.D004

`mined:2026-12-23_mine_traces_3:M369` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> One clock after the debounced enable switch reads off, the supervisor is in S_OFF: S_OFF is left only with the switch on, and every other state goes to S_OFF when it is lost.

Aliases: `mined:2026-12-23_mine_traces_3:M369`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_switch_off_means_off`
Covers: `pmic_top_sva:c_switch_off_means_off` 129050023
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.D005

`mined:2026-12-23_mine_traces_3:M518` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> Losing the switch or the host enable, or any live hard fault (OTP, UVLO, the latch read-back, the strike latch), puts the supervisor in S_OFF on the next clock, whatever state it was in: none of the three state decodes may be high then.

Aliases: `mined:2026-12-23_mine_traces_3:M518`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_shutdown_forces_off`
Covers: `pmic_top_sva:c_shutdown_forces_off` 130
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.D006

`mined:2026-12-23_mine_traces_3:M549` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> PGOOD never rises on the first clock of S_RUN, nor on any clock after the supervisor was outside S_RUN: pgood_gen's qualification restarts whenever run_active is low.

Aliases: `mined:2026-12-23_mine_traces_3:M549`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_pgood_waits_for_run`
Covers: `pmic_top_sva:c_pgood_waits_for_run` 162390366
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

### pmic_top.D007

`mined:2026-12-23_mine_traces_3:M1058` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> While the converter is enabled in S_RUN, the previous clock was in S_SS or S_RUN with every hard fault clear - the condition fault_LED lights Green_LED on, so the green LED is lit whenever the converter regulates.

Aliases: `mined:2026-12-23_mine_traces_3:M1058`
Assertions (imported, unconfirmed unless marked): `pmic_top_sva:a_run_enable_means_clean_last_clock`
Covers: `pmic_top_sva:c_run_enable_means_clean_last_clock` 68274634
Tests: suite:pmic_top_cocotb; through kills: 0 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_en_gated_by_faults` | assertion | handwritten |  | 0 |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `a_en_needs_switch_last_clock` | assertion | trace_mined |  | 0 |  (pmic_top.D001) |
| `a_en_only_switching_states` | assertion | handwritten |  | 0 |  (pmic_top.R001, pmic_top.R013) |
| `a_hiccup_decode_exclusive` | assertion | trace_mined |  | 0 |  (pmic_top.D003) |
| `a_miso_silent_without_telemetry` | assertion | handwritten |  | 0 |  (pmic_top.R008, pmic_top.R010) |
| `a_pgood_only_running` | assertion | handwritten |  | 1 |  (pmic_top.R001, pmic_top.R014) |
| `a_pgood_waits_for_run` | assertion | trace_mined |  | 0 |  (pmic_top.D006) |
| `a_pwm_on_time_capped` | assertion | contract_extracted |  | 0 |  (pmic_top.R012) |
| `a_pwm_only_when_modulator` | assertion | handwritten |  | 1 |  (pmic_top.R001) |
| `a_reset_safe` | assertion | handwritten |  | 0 |  (pmic_top.R001, pmic_top.R011, pmic_top.R015) |
| `a_run_decode_exclusive` | assertion | trace_mined |  | 0 |  (pmic_top.D002) |
| `a_run_enable_means_clean_last_clock` | assertion | trace_mined |  | 0 |  (pmic_top.D007) |
| `a_shutdown_forces_off` | assertion | trace_mined |  | 0 |  (pmic_top.D005) |
| `a_switch_off_means_off` | assertion | trace_mined |  | 0 |  (pmic_top.D004) |
| `a_switch_supply_is_pgood` | assertion | handwritten |  | 0 |  (pmic_top.R006, pmic_top.R014, pmic_top.R016) |
| `c_en_in_run` | cover | handwritten | 68274634 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `c_en_in_ss` | cover | handwritten | 5110290 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `c_en_needs_switch_last_clock` | cover | trace_mined | 73384924 |  |  (pmic_top.D001) |
| `c_hiccup` | cover | handwritten | 80 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `c_hiccup_decode_exclusive` | cover | trace_mined | 13234240 |  |  (pmic_top.D003) |
| `c_host_off_stops` | cover | handwritten | 37 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `c_latch_out_rises` | cover | handwritten | 19 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `c_latch_stat_stops` | cover | handwritten | 6 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `c_otp_stops` | cover | handwritten | 48 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `c_pgood` | cover | handwritten | 34860939 |  |  (pmic_top.R001, pmic_top.R006, pmic_top.R014, pmic_top.R016) |
| `c_pgood_left_run` | cover | handwritten | 26 |  |  (pmic_top.R001, pmic_top.R006, pmic_top.R014, pmic_top.R016) |
| `c_pgood_waits_for_run` | cover | trace_mined | 162390366 |  |  (pmic_top.D006) |
| `c_pwm_on_time_capped` | cover | contract_extracted | 4755 |  |  (pmic_top.R012) |
| `c_pwm_passed` | cover | handwritten | 28467580 |  |  (pmic_top.R001) |
| `c_pwm_truncated` | cover | handwritten | 6677 |  |  (pmic_top.R001) |
| `c_reset` | cover | handwritten | 2175 |  |  (pmic_top.R001, pmic_top.R011, pmic_top.R015) |
| `c_run_decode_exclusive` | cover | trace_mined | 68274726 |  |  (pmic_top.D002) |
| `c_run_enable_means_clean_last_clock` | cover | trace_mined | 68274634 |  |  (pmic_top.D007) |
| `c_shutdown_forces_off` | cover | trace_mined | 130 |  |  (pmic_top.D005) |
| `c_switch_off_means_off` | cover | trace_mined | 129050023 |  |  (pmic_top.D004) |
| `c_switch_off_stops` | cover | handwritten | 12 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |
| `c_uvlo_stops` | cover | handwritten | 6 |  |  (pmic_top.R001, pmic_top.R004, pmic_top.R013, pmic_top.R015) |

Live survivors (not decided equivalent):

| Mutant | Decision | Requirements |
|---|---|---|
| `pmic_top.165.CST.1` | gap | **none** |
| `pmic_top.313.AIM.328` | gap | **none** |
| `pmic_top.315.AIM.325` | gap | **none** |
| `pmic_top.325.AIM.350` | gap | **none** |
| `pmic_top.350.AIM.107` | gap | **none** |
| `pmic_top.369.AIM.225` | gap | **none** |
| `pmic_top.378.AIM.327` | gap | **none** |
| `pmic_top.388.AIM.342` | gap | **none** |
| `pmic_top.395.AIM.346` | accepted | **none** |
| `pmic_top.457.STK.2` | gap | **none** |
| `pmic_top.496.AIM.374` | undecided | **none** |
| `pmic_top.499.AIM.361` | gap | **none** |
| `pmic_top.526.AIM.302` | gap | **none** |
| `pmic_top.97.CST.1` | gap | **none** |
