# SYS

Seeded by tools/traceability/seed.py at commit 9799efe from README.md section Digital Supervisor (49 statements) and the reg_file register map. A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| SYS.R001 | none | active | The converter's inner control loop — error amplifier, PWM comparator, ramp — stays analog. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R002 | none | active | What is moving into logic is the **supervisory layer**: the sequencing, fault-latching ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R003 | none | active | The supervisor is written for a CPLD/FPGA (Quartus and PYNQ projects under `quartus/` a... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R004 | none | active | The analog protection blocks work, but each one has costs that digital removes: | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R005 | test | active | **Soft start** — RC ramp on V_ref \| Ramp time fixed by an RC pair; tolerance-dependent... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R006 | test | active | **Hiccup** — RC fault accumulator \| Retry interval set by a capacitor; hard to tune, d... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R007 | test | active | **Valley current limit** — comparator + D flip-flop \| Discrete logic, fixed blanking \... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R008 | test | active | **Fault handling** — independent per-block latches \| No coordination, no fault priorit... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R009 | none | active | The analog comparators stay — they are the fast path. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R010 | none | active | The supervisor consumes their outputs as trigger flags and owns the decision-making. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R011 | none | active | SystemVerilog source in `rtl-systemverilog/` (17 modules and a package); a Verilog-2005... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R012 | none | active | Clock, reset, inputs \| `reset_sync`, `input_sync`, `input_debounce` \| reset synchroni... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R013 | none | active | Protection \| `supervisor`, `soft_start`, `pwm_mask`, `fault_arbiter`, `hiccup_timer`, ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R014 | none | active | Status \| `pgood_gen`, `fault_LED`, `timestamp` \| qualified power-good; front-panel LE... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R015 | none | active | Telemetry \| `spi_slave`, `reg_file`, `fault_cause`, `pwm_stats` \| SPI slave with CRC;... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R016 | none | active | Top \| `pmic_top` \| wires it together; `TELEMETRY_EN` builds it with or without the te... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R017 | static | active | All timing derives from two constants in `pmic_types_pkg.sv`: the supervisor clock (50 ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R018 | static | active | Clock, reset \| `clk`, `rst_n_pin` | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R019 | static | active | From the analog side \| `Osc_in` (modulator PWM), `CP_trig`, `OTP_trig`, `UVLO_trig`, `... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R020 | static | active | SPI \| `SCK`, `CS_n`, `MOSI` in, `MISO` out | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R021 | static | active | To the power stage \| `PWM_out` (masked PWM to the LM5106), `En` (LM5106 enable), `latc... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R022 | static | active | Status \| `PGOOD`, `Green_LED`, `pgood_LED`, `Red_LED1`–`Red_LED3` | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R023 | test | active | There is no OVP input: the analog OVP comparator trips the shared latch directly, and t... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R024 | none | active | `latch_out` / `latch_stat` make the OVP latch a **shared resource rather than an analog... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R025 | test | active | **The analog comparator can trip it** — the existing fast OVP path, unchanged, still in... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R026 | test | active | **The supervisor can also trip it**, via `latch_out`, once the strike counter reaches i... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R027 | test | active | **The supervisor reads the latch back** via `latch_stat`, so it knows whether the latch... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R028 | none | active | One latch with two trip sources and one observer: analog speed where it matters, digita... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R029 | none | active | `supervisor.sv` implements the sequencing and fault arbitration. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R030 | none | active | Four states: | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R031 | test | active | `S_OFF` \| disabled \| enabled (switch and host) and no fault asserted → `S_SS` | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R032 | test | active | `S_SS` \| enabled, ramping \| ramp complete → `S_RUN`; overcurrent window → `S_HICCUP`;... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R033 | test | active | `S_RUN` \| enabled, regulating \| overcurrent window → `S_HICCUP`; fault or disable → `... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R034 | test | active | `S_HICCUP` \| disabled \| cool-down over → `S_SS` (a retry always re-ramps); fault or d... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R035 | test | active | Over-temperature, undervoltage, the latch (set by either source) or a disable force `S_... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R036 | test | active | `S_HICCUP` never returns directly to `S_RUN`: a converter that re-enables at full duty ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R037 | test | active | **Known issues:** the fault log's latch bit is never set in the full design (a latch tr... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R038 | test | active | **Known limitation, fault log:** a fault that lands during a host read of the fault rec... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R039 | none | active | **Board-level checks** still to do: level translation between the logic and the 5 V com... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R040 | none | active | **Place and route** to be redone once the testbenches are complete. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R041 | none | active | **Hardware bring-up** has not started. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R042 | test | active | 0x10 STATUS R - {write_rejected, disable_armed, spi_enable, en_switch, latch_state, pgo... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R043 | test | active | 0x11 FAULT_FLAGS R - {5'b0, cp_state, otp_state, uvlo_state} | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R044 | test | active | 0x12 STRIKE_LEVEL R - strike_level (2 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R045 | test | active | 0x13 DUTY_COUNT R - duty_count (CNT_W = 8 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R046 | test | active | 0x14 PREV_PERIOD R - prev_period (8 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R047 | test | active | 0x15 FCOUNT_RUN R - fault_count_run (5 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R048 | test | active | 0x16 FCOUNT_SS R - fault_count_ss (6 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R049 | test | active | 0x18-0x1A TIME_0..2 R - timestamp_ms bytes; the live value while rd_first = 1, else tim... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R050 | test | active | 0x1D FAULT_CAUSE R - fault_reg (5 bits) | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| SYS.R051 | test | active | 0x1E-0x20 FTIME_0..2 R - fault_time bytes | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |

## Requirement detail

### SYS.R001

`readme:Digital Supervisor/(lead)` - informative, verify by none (README sentence)

> The converter's inner control loop — error amplifier, PWM comparator, ramp — stays analog.


### SYS.R002

`readme:Digital Supervisor/(lead)` - informative, verify by none (README sentence)

> What is moving into logic is the **supervisory layer**: the sequencing, fault-latching and retry logic that is otherwise built from RC networks, comparators and discrete flip-flops.


### SYS.R003

`readme:Digital Supervisor/(lead)` - informative, verify by none (README sentence)

> The supervisor is written for a CPLD/FPGA (Quartus and PYNQ projects under `quartus/` and `fpga/`); a 10 MHz Verilog build of it was also submitted to the Silicluster v3 SKY130 shuttle (tag `silicluster-v3-submission`).


### SYS.R004

`readme:Digital Supervisor/Why move it` - informative, verify by none (README sentence)

> The analog protection blocks work, but each one has costs that digital removes:


### SYS.R005

`readme:Digital Supervisor/Why move it` - system, verify by test (README row)

> **Soft start** — RC ramp on V_ref \| Ramp time fixed by an RC pair; tolerance-dependent \| Counter-defined ramp, exact and reconfigurable


### SYS.R006

`readme:Digital Supervisor/Why move it` - system, verify by test (README row)

> **Hiccup** — RC fault accumulator \| Retry interval set by a capacitor; hard to tune, drifts \| Deterministic retry interval that doubles per strike; distinguishes a transient from a persistent fault


### SYS.R007

`readme:Digital Supervisor/Why move it` - system, verify by test (README row)

> **Valley current limit** — comparator + D flip-flop \| Discrete logic, fixed blanking \| Rolling fault window over switching cycles, in logic


### SYS.R008

`readme:Digital Supervisor/Why move it` - system, verify by test (README row)

> **Fault handling** — independent per-block latches \| No coordination, no fault priority, no record of what tripped \| One state machine with defined priority, plus a fault log and telemetry over SPI


### SYS.R009

`readme:Digital Supervisor/Why move it` - informative, verify by none (README sentence)

> The analog comparators stay — they are the fast path.


### SYS.R010

`readme:Digital Supervisor/Why move it` - informative, verify by none (README sentence)

> The supervisor consumes their outputs as trigger flags and owns the decision-making.


### SYS.R011

`readme:Digital Supervisor/Blocks` - informative, verify by none (README sentence)

> SystemVerilog source in `rtl-systemverilog/` (17 modules and a package); a Verilog-2005 copy of each, generated by sv2v with the comments carried over, in `rtl-verilog/`.


### SYS.R012

`readme:Digital Supervisor/Blocks` - informative, verify by none (README row)

> Clock, reset, inputs \| `reset_sync`, `input_sync`, `input_debounce` \| reset synchroniser; two-flop synchroniser on every asynchronous pin; debouncing of the slow fault flags


### SYS.R013

`readme:Digital Supervisor/Blocks` - informative, verify by none (README row)

> Protection \| `supervisor`, `soft_start`, `pwm_mask`, `fault_arbiter`, `hiccup_timer`, `strike_counter` \| state machine; soft-start on-time ramp; per-cycle on-time limit on the analog PWM; rolling overcurrent window; hiccup cool-down that doubles per strike; strike limit that trips the shared latch


### SYS.R014

`readme:Digital Supervisor/Blocks` - informative, verify by none (README row)

> Status \| `pgood_gen`, `fault_LED`, `timestamp` \| qualified power-good; front-panel LEDs; millisecond counter for the fault log


### SYS.R015

`readme:Digital Supervisor/Blocks` - informative, verify by none (README row)

> Telemetry \| `spi_slave`, `reg_file`, `fault_cause`, `pwm_stats` \| SPI slave with CRC; register map with key-locked thresholds; fault log; PWM period and duty measurement


### SYS.R016

`readme:Digital Supervisor/Blocks` - informative, verify by none (README row)

> Top \| `pmic_top` \| wires it together; `TELEMETRY_EN` builds it with or without the telemetry group


### SYS.R017

`readme:Digital Supervisor/Blocks` - system, verify by static (README sentence)

> All timing derives from two constants in `pmic_types_pkg.sv`: the supervisor clock (50 MHz) and the switching frequency (450 kHz).


### SYS.R018

`readme:Digital Supervisor/Pins` - system, verify by static (README row)

> Clock, reset \| `clk`, `rst_n_pin`


### SYS.R019

`readme:Digital Supervisor/Pins` - system, verify by static (README row)

> From the analog side \| `Osc_in` (modulator PWM), `CP_trig`, `OTP_trig`, `UVLO_trig`, `PGOOD_comp`, `latch_stat` (protection latch read back), `en_from_switch`


### SYS.R020

`readme:Digital Supervisor/Pins` - system, verify by static (README row)

> SPI \| `SCK`, `CS_n`, `MOSI` in, `MISO` out


### SYS.R021

`readme:Digital Supervisor/Pins` - system, verify by static (README row)

> To the power stage \| `PWM_out` (masked PWM to the LM5106), `En` (LM5106 enable), `latch_out` (trip into the shared latch), `switch_supply`


### SYS.R022

`readme:Digital Supervisor/Pins` - system, verify by static (README row)

> Status \| `PGOOD`, `Green_LED`, `pgood_LED`, `Red_LED1`–`Red_LED3`


### SYS.R023

`readme:Digital Supervisor/Pins` - system, verify by test (README sentence)

> There is no OVP input: the analog OVP comparator trips the shared latch directly, and the supervisor infers an overvoltage trip from `latch_stat` going high without its own `latch_out`.


### SYS.R024

`readme:Digital Supervisor/The shared protection latch` - informative, verify by none (README sentence)

> `latch_out` / `latch_stat` make the OVP latch a **shared resource rather than an analog-only block**:


### SYS.R025

`readme:Digital Supervisor/The shared protection latch` - system, verify by test (README bullet)

> **The analog comparator can trip it** — the existing fast OVP path, unchanged, still independent of the supervisor.


### SYS.R026

`readme:Digital Supervisor/The shared protection latch` - system, verify by test (README bullet)

> **The supervisor can also trip it**, via `latch_out`, once the strike counter reaches its limit: a fault that keeps returning after every hiccup retry is shut down hard instead of retried forever.


### SYS.R027

`readme:Digital Supervisor/The shared protection latch` - system, verify by test (README bullet)

> **The supervisor reads the latch back** via `latch_stat`, so it knows whether the latch is still set or the user has drained it with the reset button, and sequences a restart accordingly.


### SYS.R028

`readme:Digital Supervisor/The shared protection latch` - informative, verify by none (README sentence)

> One latch with two trip sources and one observer: analog speed where it matters, digital judgement where it matters, and no second disconnect path to keep consistent.


### SYS.R029

`readme:Digital Supervisor/Supervisory state machine` - informative, verify by none (README sentence)

> `supervisor.sv` implements the sequencing and fault arbitration.


### SYS.R030

`readme:Digital Supervisor/Supervisory state machine` - informative, verify by none (README sentence)

> Four states:


### SYS.R031

`readme:Digital Supervisor/Supervisory state machine` - system, verify by test (README row)

> `S_OFF` \| disabled \| enabled (switch and host) and no fault asserted → `S_SS`


### SYS.R032

`readme:Digital Supervisor/Supervisory state machine` - system, verify by test (README row)

> `S_SS` \| enabled, ramping \| ramp complete → `S_RUN`; overcurrent window → `S_HICCUP`; fault or disable → `S_OFF`


### SYS.R033

`readme:Digital Supervisor/Supervisory state machine` - system, verify by test (README row)

> `S_RUN` \| enabled, regulating \| overcurrent window → `S_HICCUP`; fault or disable → `S_OFF`


### SYS.R034

`readme:Digital Supervisor/Supervisory state machine` - system, verify by test (README row)

> `S_HICCUP` \| disabled \| cool-down over → `S_SS` (a retry always re-ramps); fault or disable → `S_OFF`


### SYS.R035

`readme:Digital Supervisor/Supervisory state machine` - system, verify by test (README sentence)

> Over-temperature, undervoltage, the latch (set by either source) or a disable force `S_OFF` from every state.


### SYS.R036

`readme:Digital Supervisor/Supervisory state machine` - system, verify by test (README sentence)

> `S_HICCUP` never returns directly to `S_RUN`: a converter that re-enables at full duty into an unresolved fault is how a hiccup mode becomes a destructive oscillation.


### SYS.R037

`readme:Digital Supervisor/Still open` - system, verify by test (README bullet)

> **Known issues:** the fault log's latch bit is never set in the full design (a latch trip is still visible through the STATUS latch bit and `Red_LED1`, and only a reset clears it); there is no minimum pulse width in `S_RUN`. The two equality-compare bugs - MAX_ON lowered during soft start, and MAX_STRIKES lowered below the strike count - are fixed and covered by the `soft_start` and `strike_counter` checkers. A MAX_ON written in `S_RUN` reaches the gate at the next soft start, by design: the duty ceiling only moves through a ramp, and the held one passed the same downward-only clamp.


### SYS.R038

`readme:Digital Supervisor/Still open` - system, verify by test (README bullet)

> **Known limitation, fault log:** a fault that lands during a host read of the fault record can be lost. Every cause stops the converter on the next clock, and the log only captures while running, so a cause captured after `FAULT_CAUSE` (0x1D) is sent but before the 0x20 byte completes is cleared unseen, and a read clear on a cause's first clock drops it. A latched OVP never shows in the log, because the reset that drains the latch also resets the log. Kept as designed; see the `fault_cause` header.


### SYS.R039

`readme:Digital Supervisor/Still open` - informative, verify by none (README bullet)

> **Board-level checks** still to do: level translation between the logic and the 5 V comparators and driver, and the effect on the analog loop of re-timing the PWM through the supervisor's clock.


### SYS.R040

`readme:Digital Supervisor/Still open` - informative, verify by none (README bullet)

> **Place and route** to be redone once the testbenches are complete.


### SYS.R041

`readme:Digital Supervisor/Still open` - informative, verify by none (README bullet)

> **Hardware bring-up** has not started.


### SYS.R042

`regmap:0x10` - system, verify by test (register-map row that presents another module's state: en_switch, latch_state, pgood, sup_state)

> 0x10 STATUS R - {write_rejected, disable_armed, spi_enable, en_switch, latch_state, pgood, sup_state[1:0]}


### SYS.R043

`regmap:0x11` - system, verify by test (register-map row that presents another module's state: cp_state, otp_state, uvlo_state)

> 0x11 FAULT_FLAGS R - {5'b0, cp_state, otp_state, uvlo_state}


### SYS.R044

`regmap:0x12` - system, verify by test (register-map row that presents another module's state: strike_level)

> 0x12 STRIKE_LEVEL R - strike_level (2 bits)


### SYS.R045

`regmap:0x13` - system, verify by test (register-map row that presents another module's state: duty_count)

> 0x13 DUTY_COUNT R - duty_count (CNT_W = 8 bits)


### SYS.R046

`regmap:0x14` - system, verify by test (register-map row that presents another module's state: prev_period)

> 0x14 PREV_PERIOD R - prev_period (8 bits)


### SYS.R047

`regmap:0x15` - system, verify by test (register-map row that presents another module's state: fault_count_run)

> 0x15 FCOUNT_RUN R - fault_count_run (5 bits)


### SYS.R048

`regmap:0x16` - system, verify by test (register-map row that presents another module's state: fault_count_ss)

> 0x16 FCOUNT_SS R - fault_count_ss (6 bits)


### SYS.R049

`regmap:0x18-0x1A` - system, verify by test (register-map row that presents another module's state: rd_first, timestamp_ms)

> 0x18-0x1A TIME_0..2 R - timestamp_ms bytes; the live value while rd_first = 1, else timestamp_snap


### SYS.R050

`regmap:0x1D` - system, verify by test (register-map row that presents another module's state: fault_reg)

> 0x1D FAULT_CAUSE R - fault_reg (5 bits)


### SYS.R051

`regmap:0x1E-0x20` - system, verify by test (register-map row that presents another module's state: fault_time)

> 0x1E-0x20 FTIME_0..2 R - fault_time bytes


## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
