

--Work in progress--



# Synchronous Buck PMIC — 5 V / 5 A Converter

**A complete discrete-component synchronous buck converter with integrated analog control architecture and comprehensive protection — demonstrating full-stack power electronics design from specification through simulation and component selection.**

This project showcases end-to-end power converter development: topology design, control loop synthesis, behavioral simulation verification, and automated component optimization. Every functional block—oscillator, PWM generation, feedback compensation, gate drive, and protection circuits—is implemented discretely and documented for transparency.

---

## Technical Specifications

| Specification | Value |
|---|---|
| **Output Voltage** | 5 V @ 5 A (25 W nominal) |
| **Input Voltage Range** | 10.8 V – 22 V |
| **Switching Frequency** | 450 kHz |
| **Topology** | Synchronous buck (voltage-mode control) |
| **Control Method** | Analog Type III compensator with valley current sensing |
| **Gate Driver** | LM5106 high/low-side driver |
| **Protection Features** | 4-tier architecture: soft-start, cycle-by-cycle current limiting, hiccup-mode fault recovery, and static safeguards (UVLO/OVP/OTP) |

---

## Design Philosophy

Rather than relying on black-box integrated PMIC controllers, this project implements control and protection discretely, enabling:

- **Full architectural transparency** — all subsystems (oscillator, PWM, error amplifier, gate drive, protection) are visible and tunable
- **Specification-driven design** — Type III compensator optimized for three representative load conditions (µA, 100 mA, 5 A) to ensure stability across the full operating range
- **Verification through simulation** — comprehensive LTspice behavioral models validate performance before hardware implementation
- **Systematic component selection** — automated Python pipeline ranks MOSFETs against real drive conditions rather than relying on manual datasheet analysis
- **Production-grade robustness** — four-tier protection architecture addresses short-circuit, overcurrent, overvoltage, thermal, and input-fault conditions

---

## System Architecture

The control architecture is partitioned into functional subsystems:

```
INPUT → [Reverse Polarity] → [Power Stage: HS/LS MOSFETs + L + C]
                                    ↓ (V_out, I_sense)
         [UVLO/OVP] ←– [Feedback Network] ←– [Soft Start]
              ↓
    [Oscillator] (450 kHz)
         ↓
    [PWM Generator] → [Gate Driver (LM5106)] → [Dead-time Logic]
         ↑
  [Type III Compensator] ← [Feedback path]
         ↑
  [Protection: Max on-time, Valley current limit, Hiccup, Thermal]
```

The protection and sequencing blocks in that last row are the ones migrating into the digital supervisor (work in progress); the inner voltage loop stays analog.

### Functional Blocks

**Oscillator** — 450 kHz timing reference with sawtooth ramp generation  
**PWM Generator** — produces masked PWM signal synchronized to oscillator ramp  
**Type III Compensator** — analog feedback controller with 3-pole/2-zero topology tuned across load extremes  
**Gate Driver Stage** — LM5106 with programmable dead-time and bootstrap operation  
**Soft Start** — controlled ramp-up of feedback reference to limit inrush current  
**Valley Current Limiting** — INA181 current-sense amplifier with low-side sense resistor and zero-crossing detector  
**Hiccup Mode** — RC-based shutdown and automatic retry under sustained fault conditions  
**Output Overvoltage Protection** — latching comparator with PMOS series disconnect  
**Input Undervoltage Lockout** — hysteresis-based gate shutdown below minimum input threshold  
**Thermal Protection** — NTC thermistor-based cutoff at safe operating limits  

All blocks are implemented in the LTspice schematics under `simulations/`.

---

## Control Loop Design

### Type III Compensator Synthesis

The compensator was designed in MATLAB using power-stage plant extraction and classical control synthesis. It maintains adequate gain and phase margins across all three representative load conditions — critical since a Type III optimised at only nominal load can lose stability at the light-load extreme, as this project found out the hard way (see [Design History](#design-history-why-the-compensator-was-retuned)).

#### Reproducing the analysis

`Compensator_tuner_results_and_interpretations.m` is a **plotting and margin-extraction script, not a standalone design script.** It expects `G` (plant), `C` (compensator), and the `IOTransfer_*` closed-loop objects to already exist in the workspace. Those come from the saved Control System Designer sessions:

| Session file | Operating point |
|---|---|
| `Compensator_tuning_session_very_light_load_uA.mat` | µA load |
| `Compensator_tuning_session_light_load_(100ma).mat` | 100 mA load |
| `Compensator_tuning_session_heavy_load_(5A).mat` | 5 A load |
| `Compensator_tuning_session_old.mat` | Superseded — see [Design History](#design-history-why-the-compensator-was-retuned) |

To regenerate a figure set:

```matlab
load('Compensator_tuning_session_heavy_load_(5A).mat')   % defines G, C, IOTransfer_*
Run_Name = '5A_Heavy_Load';                              % must match, it names the exports
Compensator_tuner_results_and_interpretations
```

The script writes both a 300 dpi `.png` and a vector `.pdf` for each of the five figures — the PNGs are what this README embeds, the PDFs are the LaTeX-ready copies under `graphs_or_pdfs/`.

#### Power Stage Plant Analysis

| Very Light Load (µA) | Light Load (100 mA) | Nominal Load (5 A) |
|---|---|---|
| ![Power Stage Plant - µA](simulations/pictures/Very_light_load_uA/Figure1_Power_Stage_Plant_uA_very_Light_Load.png) | ![Power Stage Plant - 100mA](simulations/pictures/Light_loads_100mA/Figure1_Power_Stage_Plant_100mA_Light_Load.png) | ![Power Stage Plant - 5A](simulations/pictures/Heavy_loads_5A/Figure1_Power_Stage_Plant_5A_Heavy_Load.png) |

**Plant gain, poles, and zeros extracted via MATLAB transfer function analysis. Critical for compensator design tuning across all three load points.**

#### Compensator Frequency Response

| Very Light Load (µA) | Light Load (100 mA) | Nominal Load (5 A) |
|---|---|---|
| ![Compensator - µA](simulations/pictures/Very_light_load_uA/Figure2_Type_III_Compensator_uA_very_Light_Load.png) | ![Compensator - 100mA](simulations/pictures/Light_loads_100mA/Figure2_Type_III_Compensator_100mA_Light_Load.png) | ![Compensator - 5A](simulations/pictures/Heavy_loads_5A/Figure2_Type_III_Compensator_5A_Heavy_Load.png) |

**Type III compensator Bode magnitude and phase. Designed to provide adequate gain while ensuring phase margin across all load points.**

#### Closed-Loop Stability Margins

| Very Light Load (µA) | Light Load (100 mA) | Nominal Load (5 A) |
|---|---|---|
| ![Loop Gain - µA](simulations/pictures/Very_light_load_uA/Figure3_Loop_Gain_Margins_uA_very_Light_Load.png) | ![Loop Gain - 100mA](simulations/pictures/Light_loads_100mA/Figure3_Loop_Gain_Margins_100mA_Light_Load.png) | ![Loop Gain - 5A](simulations/pictures/Heavy_loads_5A/Figure3_Loop_Gain_Margins_5A_Heavy_Load.png) |

**Loop gain T(jω) with margins annotated by `margin()` in MATLAB. Crossover sits at ~56 kHz — roughly f_sw/8 — in all three cases, and the high-frequency compensator pole lands at 319 kHz below the switching frequency:**

| Load | Gain margin | Phase margin | Crossover f_c |
|---|---|---|---|
| Very light (µA) | 19.2 dB | 61.9° | 56.21 kHz |
| Light (100 mA) | 19.2 dB | 61.9° | 56.21 kHz |
| Nominal (5 A) | 19.3 dB | 63.9° | 56.18 kHz |

**The margins barely move across five decades of load current — that invariance is the design goal, not the absolute numbers. What does change is the LC double-pole peak visible in the magnitude plots: heavily damped by the load resistor at 5 A, sharp and high-Q in the µA case. The compensator is shaped to tolerate the worst of those.**

#### System Overlay Comparison

| Very Light Load (µA) | Light Load (100 mA) | Nominal Load (5 A) |
|---|---|---|
| ![System Overlay - µA](simulations/pictures/Very_light_load_uA/Figure4_System_Overlay_uA_very_Light_Load.png) | ![System Overlay - 100mA](simulations/pictures/Light_loads_100mA/Figure4_System_Overlay_100mA_Light_Load.png) | ![System Overlay - 5A](simulations/pictures/Heavy_loads_5A/Figure4_System_Overlay_5A_Heavy_Load.png) |

**Plant G(s), compensator C(s), and loop gain T(s) = G(s)C(s) on one axis, showing how the compensator's gain shaping places crossover and allocates margin. The plant's LC peak sharpening from left to right is what the compensator has to absorb.**

#### Transient Response

| Very Light Load (µA) | Light Load (100 mA) | Nominal Load (5 A) |
|---|---|---|
| ![Transients - µA](simulations/pictures/Very_light_load_uA/Figure5_System_Transients_uA_very_Light_Load.png) | ![Transients - 100mA](simulations/pictures/Light_loads_100mA/Figure5_System_Transients_100mA_Light_Load.png) | ![Transients - 5A](simulations/pictures/Heavy_loads_5A/Figure5_System_Transients_5A_Heavy_Load.png) |

**System transient response showing: reference step tracking, control effort (compensator output), line disturbance recovery (V_in step), load transient rejection (I_out step), and noise susceptibility across all three load extremes.**

---

## Design History: Why the Compensator Was Retuned

`old_vernon_k_tuner/` and `old_vernon_k_tuner_results/` hold a **superseded compensator design**, kept deliberately because the failure is more instructive than the fix.

**The original approach** tuned the Type III network with the K-factor method against the plant at a single operating point. On paper it looked healthy — **21.8 dB gain margin, 60.2° phase margin at 56.21 kHz crossover**, margins comparable to the design that replaced it.

**What the single-point analysis hid** is that the LC double pole's Q is a function of load. The load resistor damps the resonance; as load current falls, damping disappears and the peak grows sharply. Compare the loop-gain magnitude plots: the legacy plot rolls off smoothly with no visible resonance, while the current µA and 100 mA plots show a tall, narrow LC peak. The K-factor tuning had been fitted to the damped, heavy-load plant, and the phase boost it produced was not enough at the LC double pole once Q rose.

**The failure mode in simulation:** at light load the output oscillated and inductor current rang to **±15 A** — three times the 5 A rating, on a converter that was nominally stable.

**The fix** was to reshape the compensator to damp the LC double pole harder, then re-verify at three load points spanning five decades (5 A, 100 mA, µA) instead of one. The result is the design documented above: ~19 dB gain margin and 62–64° phase margin at *every* load point, with ~150° of phase boost.

**Why the legacy files stay in the repository:** a stability analysis at one operating point is not a stability analysis. The old figures are the evidence — good margins at the design point, latent instability everywhere else. `Compensator_tuning_session_old.mat` is the corresponding MATLAB session, and the legacy folders also carry the two direct LTspice AC sweeps (`Power_stage_bode_LTSPICE.pdf`, `Compensator_Bode_LTSPICE.pdf`, `TOTAL_loop_LTSPICE.pdf`) that cross-checked the MATLAB plant against the actual circuit.

---

## Converter Waveforms

### LTspice Behavioral Simulation Results

The complete system is modeled in LTspice using switch-based MOSFET abstractions and behavioral voltage/current sources. The following waveforms demonstrate the synthesized converter performance:

#### Output Voltage Regulation

![Output Voltage Waveform](simulations/graphs_or_pdfs/vout_heavy_load.png)

**Clean 5 V output with minimal ripple and smooth transient response. Output voltage settles within regulation band during soft-start and stabilizes at steady-state.**

#### Switch Node Switching Dynamics

![Switch Node Voltage](simulations/graphs_or_pdfs/switch_node.png)

**Synchronous switching between high-side (22 V) and low-side (0 V) at 450 kHz. Dead-time insertion (shown as voltage slew between rail-to-rail) prevents destructive shoot-through current between high-side and low-side MOSFETs.**

#### Power Good Signal

![Power Good Indicator](simulations/graphs_or_pdfs/pgood_working.png)

**Output valid signal derived from soft-start ramp control voltage. Indicates when output has settled within regulation band and is safe for downstream circuits to operate.**

---

## Protection Architecture

A multi-tier fault response strategy ensures safe operation across fault scenarios:

| Tier | Mechanism | Response |
|---|---|---|
| **Tier 1: Soft Start** | Controlled ramp-up of reference voltage | Limits inrush current and transient overshoot at power-on |
| **Tier 2: Cycle-by-Cycle Current Limit** | Valley current sensing with low-side resistor | Hard current ceiling each switching cycle |
| **Tier 3: Hiccup Mode** | RC-based fault accumulator | Automatic shutdown and retry under sustained overcurrent |
| **Tier 4: Static Protection** | UVLO, OVP latch, thermal cutoff, reverse-polarity diode | Persistent faults or hazardous conditions |

---

## Circuit Implementation

### Power Stage & Gate Drive

![Power Stage](simulations/pictures/Plant.png)

**High-side and low-side MOSFETs** driven by LM5106 gate driver. Current-sense amplifier (INA181) provides valley current feedback. Synchronous rectification eliminates Schottky diode forward drop losses. Dead-time logic prevents shoot-through during switching transitions.


### Oscillator & PWM Generation

![Oscillator Circuit](simulations/pictures/Oscillator.png)

**OPA365 comparator** generates 450 kHz sawtooth ramp. Threshold comparator produces masked PWM synchronized to ramp and compensator feedback signal. Timing reference is stable across input voltage and temperature variations.

**Oscillator Characteristics:**
- Free-running 450 kHz frequency reference
- Ramp amplitude: 4V
- Minimal startup transient; immediate lock at power-on

### Type III Compensator Network

![Type III Compensator](simulations/pictures/compensator.png)

**OPA365 op-amp** with passive RC pole-zero network implements the Type III transfer function: three poles and two zeros, providing the phase boost needed to cross over above the LC resonance. Tuned for bandwidth, phase margin, and DC gain across all three load conditions.

**Compensator Parameters:**
- Poles: one integrator pole at the origin (for zero steady-state error), plus two high-frequency poles — the upper one at 319 kHz, placed below f_sw to attenuate switching ripple
- Zeros: a coincident pair near the LC double pole, providing the phase boost at crossover
- DC gain: set by the feedback divider; the integrator supplies the low-frequency gain
- Measured phase boost: ~150° at crossover (annotated on the Figure 2 plots)

### Soft Start Circuit

![Soft Start](simulations/pictures/Soft_start.png)

**Controlled ramp-up of V_ref** during startup prevents excessive inrush current and transient overshoot. Soft-start period typically 50–100 ms, limiting di/dt during converter bring-up.

**Protection Features:**
- Prevents input current surge during cold start
- Reduces output voltage overshoot
- Minimizes stress on input supply and filter capacitors

### Valley Current Limiting (SCP/OCP)

![SCP/OCP Trigger](simulations/pictures/SCP_OCP.png)

**INA181 current-sense amplifier** measures low-side valley current. Zero-crossing detector (TLV3501) with hysteresis feedback triggers cycle-by-cycle current limiting through D flip-flop logic. Current limit threshold set via programmable resistor network.

**Current Sensing Method:**
- Valley current detection (minimum inductor current each cycle)
- Enables accurate limiting independent of inductor DCR
- Early overcurrent warning before destructive transients

### Over-Temperature Protection

![Over-Temperature Circuit](simulations/pictures/OTP.png)

**NTC thermistor** biased with precision resistors. Threshold comparator monitors temperature and disables power stage if junction temperature exceeds safe limit (typically 125–150°C).

**Thermal Management:**
- NTC thermistor mounted near high-power MOSFETs
- Hysteresis prevents oscillation near threshold
- Fault indication sent to external monitoring circuit

### Output Overvoltage Protection

![OVP Circuit](simulations/pictures/OVP.png)

**Latching comparator** monitors output voltage. On overvoltage event, PMOS series disconnect (2N3906) disconnects load from converter. Manual intervention required to restore operation.

**OVP Characteristics:**
- Threshold: 5.5 V (10% above nominal)
- Latch behavior: One-shot trigger, requires reset
- PMOS disconnect: Minimal leakage in fault state

---

## Digital Supervisor — *work in progress*

The converter's inner control loop — error amplifier, PWM comparator, ramp — stays analog. What is moving into logic is the **supervisory layer**: the sequencing, fault-latching and retry logic that is otherwise built from RC networks, comparators and discrete flip-flops. The supervisor is written in SystemVerilog for a CPLD/FPGA (a Quartus project for an Intel MAX 10 under `quartus/`, and a PYNQ-Z2 bench harness under `fpga/`); a 10 MHz Verilog build of it was also submitted to the Silicluster v3 SKY130 shuttle (tag `silicluster-v3-submission`).

> **Status:** the RTL for every planned block exists, every module has a unit testbench or suite and all of them pass, and the whole supervisor passes its integration testbench and its cocotb suite. The digital side is **not finished**: the top-level (`pmic_top`) verification is still being closed — every result that waits on it is marked **Pending pmic_top completion** below — known issues are still open, no property is formally proved, and nothing has run on hardware yet.

### Why move it

The analog protection blocks work, but each one has costs that digital removes:

| Analog today | Limitation | What digital gives |
|---|---|---|
| **Soft start** — RC ramp on V_ref | Ramp time fixed by an RC pair; tolerance-dependent | Counter-defined ramp, exact and reconfigurable |
| **Hiccup** — RC fault accumulator | Retry interval set by a capacitor; hard to tune, drifts | Deterministic retry interval that doubles per strike; distinguishes a transient from a persistent fault |
| **Valley current limit** — comparator + D flip-flop | Discrete logic, fixed blanking | Rolling fault window over switching cycles, in logic |
| **Fault handling** — independent per-block latches | No coordination, no fault priority, no record of what tripped | One state machine with defined priority, plus a fault log and telemetry over SPI |

The analog comparators stay — they are the fast path. The supervisor consumes their outputs as trigger flags and owns the decision-making.

#### What stays analog

| Stays analog | Why |
|---|---|
| Error amplifier, Type III compensator, oscillator ramp, PWM comparator | the voltage loop itself. The supervisor receives the modulator's PWM on `Osc_in` and passes it through to the LM5106; it can shorten a pulse, never lengthen one |
| The 70% analog duty clamp | the primary duty limit. The digital ceiling sits above it at 75%, as a backstop |
| LM5106 dead time and bootstrap | gate-drive timing, set by the driver and RDT |
| Valley-current, OTP, UVLO and PGOOD comparators | the sensing. Each comparator output becomes a flag the supervisor synchronises and judges |
| OVP comparator, SCR protection latch and PMOS disconnect | the hard overvoltage path trips without the logic, so a supervisor fault cannot defeat it (see *The shared protection latch*) |

### Architecture

Simplified data flow of `pmic_top` (`rtl-systemverilog/pmic_top.sv`). The pins under INPUTS are asynchronous; nothing past the conditioning column sees a raw pin.

```
 rst_n_pin ---> [reset_sync] ---> rst_n, to every block              clk, 50 MHz: the only clock

 INPUTS (asynchronous pins)              CONDITIONING
 Osc_in, CP_trig, PGOOD_comp ----------> [input_sync] -----------------------------------+
 OTP_trig, UVLO_trig, latch_stat ------> [input_sync] -> [input_debounce, 1 ms / 200 us] +
 en_from_switch -----------------------> [input_sync] -> [input_debounce, 20 ms] --------+
                                                                                         |
 PROTECTION AND SEQUENCING                                                               v
 [fault_arbiter]   overcurrent window --- window_trip, window_trip_SS ------------> [supervisor] ---> En
 [soft_start]      on-time ramp --------- SS_done --------------------------------> S_OFF  S_SS
 [hiccup_timer]    cool-down ------------ hiccup_done ----------------------------> S_RUN  S_HICCUP
 [strike_counter]  strikes -------------- latch_assert --------------------------->      |
       ^                                                                                 |
       +------------- ss_active, run_active, hiccup_active (state decode) ---------------+

 OUTPUTS
 [soft_start] --- ceiling ---> [pwm_mask] <--- Osc_in ------------------------------------> PWM_out
 [strike_counter] ------------------------------------------------------------------------> latch_out
 [pgood_gen] <--- PGOOD_comp, run_active -------------------------------------------------> PGOOD, switch_supply
 [fault_LED] <--- faults, latch, strikes, state, PGOOD -----------------------------------> Green_LED, pgood_LED, Red_LED1-3

 TELEMETRY (TELEMETRY_EN = 1 only)
 SCK, CS_n, MOSI -> [input_sync] -> [input_debounce, 8 clocks] -> [spi_slave] ------------> MISO
                                                                       ^
                                                                       v
 spi_enable, thresholds and limits, to the blocks above <-------- [reg_file] <--- status, counters,
                                                                       ^          fault record, time
                                                     [fault_cause] [timestamp] [pwm_stats]
```

The supervisor's state decode (`ss_active`, `run_active`, `hiccup_active`) goes to every block that acts in one state only; `reg_file` supplies the writable thresholds (`trip_run`, `trip_ss`, `max_strikes`, `max_on_limit`, `hiccup_base`, `cycles_per_step`, `clean_run_target`) and the host enable. With `TELEMETRY_EN = 0` the telemetry row is not built and those values are tied to the package defaults that `reg_file` resets to, so the reduced build behaves exactly as a full build whose host never writes.

#### Clocking and reset

- **One clock domain.** Every flop runs on `clk`, the 50 MHz external oscillator. SCK is oversampled as data, never used as a clock, so there is no second domain, nothing on the global clock network but `clk`, and no tri-state anywhere in the design.
- **Every count is derived, not hand-computed.** `pmic_types_pkg.sv` derives every timing constant from two quantities, `CLK_HZ` and `CONVERTOR_HZ` (450 kHz): 111 clocks per switching period. The true ratio is 111.1; every counter re-references to a PWM edge each cycle, so the fraction never accumulates. Changing either frequency moves every dependent count: the 10 MHz Silicluster build was made by changing `CLK_HZ`, and the counters narrowed as derived (see the area log under *Implementation targets*).
- **`reset_sync`** asserts reset asynchronously the instant `rst_n_pin` falls and releases it synchronously two clocks after it rises, so every flop leaves reset on the same edge. `rst_n_pin` is wired to the protection latch's manual drain button, so draining the SCR also resets the logic.
- **`input_sync`** — one two-flop synchroniser per asynchronous pin, in `pmic_top` and nowhere else, with an asynchronous clear so the flops hold a defined level before the first clock. Each reset value is the fail-safe level for its pin: a fault flag resets to *fault asserted*, the enable switch to *off*, and the SPI lines to their idle levels (CS high, SCK and MOSI low) so that leaving reset manufactures no edge.
- **`input_debounce`** — a disagreement counter: the output follows the input only after the input has held a new level continuously for the qualification time, and any disagreement restarts the count. Assert and release times are set per instance:

| Pin | Synchroniser reset | Debounce (assert / release) | Why |
|---|---|---|---|
| `CP_trig` | 1 | none | `fault_arbiter`'s rolling window is the duration filter; a second layer would only slow the fastest protection |
| `OTP_trig`, `UVLO_trig`, `latch_stat` | 1 | 1 ms / 200 µs, output resets to 1 | slow flags by nature — a thermal event develops over tens of milliseconds, an input sag over mains or load timescales — so a millisecond loses nothing real while rejecting switch-node pickup, ground bounce on load steps and rail-changeover transients. The failure guarded against is a false shutdown of a healthy board |
| `en_from_switch` | 0 | 20 ms / 20 ms, output resets to 0 | mechanical contacts bounce equally on make and break; fail-safe for an enable is off |
| `PGOOD_comp` | 0 | none | `pgood_gen` qualifies the assertion itself, and its drop must be immediate |
| `Osc_in` | 0 | none | it is the PWM |
| `SCK`, `CS_n`, `MOSI` | 0 / 1 / 0 | 8 clocks (160 ns) both ways, identical on all three | equal delay keeps MOSI aligned to the SCK edge it is sampled on. 160 ns is far longer than a switch-node edge couples in and far shorter than the 500 ns SCK half-period at 1 MHz; noise longer than that is caught by the CRC |

### Blocks

SystemVerilog source in `rtl-systemverilog/` (17 modules and a package); a Verilog-2005 copy of each, generated by sv2v with the comments carried over, in `rtl-verilog/`. Values below are the 50 MHz build's.

| Group | Module | Role |
|---|---|---|
| Clock, reset, inputs | `reset_sync` | reset synchroniser: asynchronous assert, release two clocks after the pin |
| | `input_sync` | two-flop synchroniser on every asynchronous pin, fail-safe reset value per instance |
| | `input_debounce` | disagreement-counter debouncer for the slow fault flags, the enable switch and the SPI line filters |
| Protection | `supervisor` | the four-state FSM; drives `En`, gated combinationally by the fault inputs |
| | `soft_start` | ramps the on-time ceiling from `MIN_ON_COUNTS` (12 clocks) to `max_on_limit` (83), one clock every `cycles_per_step` (16) switching cycles — 71 steps, about 2.5 ms at the defaults — then asserts `SS_done`. The ceiling is held through `S_RUN` and returns to the floor in every other state, so a retry always re-ramps; a `MAX_ON` written in `S_RUN` takes effect at the next ramp |
| | `pwm_mask` | per-cycle on-time limiter: counts each `Osc_in` pulse and truncates it at the ceiling (enforced on-time is the ceiling + 1 clock), re-arming in the low phase. It only shortens pulses, so the analog modulator keeps control below the ceiling. `PWM_out` is not gated by `En` in logic: the LM5106 enable already holds both gates low |
| | `fault_arbiter` | rolling overcurrent window. Samples `CP_trig` once per switching cycle at the PWM rising edge — the end of low-side conduction, where inductor current is at its valley — reading the comparator from 5 clocks (100 ns) earlier so the sample is never taken while the switch node slews. Trips at 12 faulted cycles of the last 16 in `S_RUN` and 28 of 32 in `S_SS`, each trip only in its own state |
| | `hiccup_timer` | cool-down: holds the gate drive off for `hiccup_base << strike_level` clocks, then asserts `hiccup_done`. Counts clocks, not switching cycles — the power stage is off, so there is no PWM to count |
| | `strike_counter` | one strike per entry into `S_HICCUP`; `latch_assert` on the entry that reaches `max_strikes`. A fault-free stretch of `clean_run_target` cycles (1 s) in `S_RUN` clears the strikes. `latch_assert` is set-only and clears only with reset |
| Status | `pgood_gen` | `PGOOD` after 4,050 switching cycles (9 ms) of a good rail in `S_RUN`; drops on the same clock either condition fails. `switch_supply` carries the same value on its own pin, because it sources the NPN base current for the housekeeping-rail changeover |
| | `fault_LED` | front-panel indicators: what is wrong *now* (below). Status only; removing it leaves the converter functionally identical |
| | `timestamp` | free-running millisecond counter, 24 bits (wraps after about 4.66 h), for the fault log. Milliseconds, not switching cycles, so it keeps counting in `S_HICCUP` and `S_OFF`, where elapsed time matters most |
| Telemetry | `spi_slave` | SPI Mode 0 slave, oversampled in the `clk` domain; frames, CRC-8, SCK idle timeout (see *Host interface*) |
| | `reg_file` | the register map: status, counters, the fault record, keyed writes, clamped thresholds, the host enable and its watchdog |
| | `fault_cause` | the fault log: a one-hot record of every cause that interrupted operation since the host last read it, with the time of the first |
| | `pwm_stats` | length of the previous switching period and of its high phase, in clocks. Raw counts, not a duty quotient: a variable-denominator divide costs a few hundred logic elements and would not close timing at 50 MHz, the reading MCU divides for free, and the raw period doubles as switching-frequency telemetry. The period is measured, not assumed, because the analog oscillator drifts with temperature and tolerance |
| Top | `pmic_top` | instances and wires the blocks, holds all clock-domain crossing; `TELEMETRY_EN` builds it with or without the telemetry group |

#### Constants and where they come from

All in `rtl-systemverilog/pkg/pmic_types_pkg.sv`, except where a module is named. Writable ones are the reset values of `reg_file` registers.

| Constant | Value | Reason |
|---|---|---|
| `CLK_HZ`, `CONVERTOR_HZ` | 50 MHz, 450 kHz; 111 clocks per period | every count below derives from these two |
| `MIN_ON_COUNTS` | 12 clocks (240 ns, about 10.8% duty) | the LM5106 delays turn-on but not turn-off, so every pulse reaches the gate up to 128 ns short (160 ns maximum turn-on delay against 32 ns typical turn-off, RDT = 10 kΩ). 112 ns at the gate is the design minimum to drive the FET past the Miller plateau. `ns_to_clks` rounds up, because every caller asks for a minimum |
| `MAX_ON_COUNTS_DEFAULT` | 83 clocks (75%), writable down to 12 | above the 70% analog clamp, so the mask is a secondary backstop, never the primary limiter |
| `CYCLES_PER_STEP_DEFAULT` | 16 cycles, writable 1–64 | soft-start ramp rate |
| `WINDOW_RUN` / `TRIP_RUN_DEFAULT` | 16 cycles / 12, writable 1–16 | sustained overcurrent while regulating is a load fault |
| `WINDOW_SS` / `TRIP_SS_DEFAULT` | 32 cycles / 28, writable 1–32 | elevated current in soft start is expected while the output capacitor charges from zero |
| `BLANK_CLKS` (`fault_arbiter`) | 5 clocks (100 ns) | keeps the valley sample inside low-side conduction at every duty, away from the high-side turn-on edge |
| `HICCUP_BASE_MS` | 5 ms, writable 1–20 ms | doubled per strike: with the defaults a first strike cools down for 10 ms, a second for 20 ms, and the third entry trips the latch |
| `MAX_STRIKES_DEFAULT` | 3, writable downward only | raising it would allow more retries into a persistent fault, and would widen the strike and timer counters |
| `CLEAN_RUN_MS` | 1 s (450,000 cycles), writable 100 ms – 2^19−1 cycles | unrelated transients separated in time cannot add up to a permanent shutdown |
| `PGOOD_DELAY_MS` | 9 ms (4,050 cycles) | the rail must be continuously good before the secondary circuitry is moved off the input LDO onto the converter's own output |
| `DEBOUNCE_ASSERT_CLKS` / `_RELEASE_CLKS` | 1 ms / 200 µs | the slow fault flags (see the debounce table) |
| `SPI_FILTER_CLKS` | 8 clocks (160 ns) | the SPI line filters |
| `LED_BLINK_HALF_CLKS` (`fault_LED`) | 125 ms | the strike blink on `Red_LED1` |
| `TIMESTAMP_W` | 24 bits of milliseconds | about 4.66 h before it wraps; the fault log is read during a debug session, not weeks later |
| `SCK_IDLE_TIMEOUT_CLKS` (`spi_slave`) | 2 ms | a frame whose SCK stops is poisoned rather than left open |
| `WD_TIMEOUT_MS` (`reg_file`) | 5,000 ms | host silence tolerated before a host disable is released |
| `ARM_TIMEOUT_W` (`reg_file`) | 2^16 clocks, about 1.3 ms | an armed key lapses: far longer than any legal transaction, far shorter than a human notices |

### Pins

| Direction | Pins |
|---|---|
| Clock, reset | `clk`, `rst_n_pin` |
| From the analog side | `Osc_in` (modulator PWM), `CP_trig`, `OTP_trig`, `UVLO_trig`, `PGOOD_comp`, `latch_stat` (protection latch read back), `en_from_switch` |
| SPI | `SCK`, `CS_n`, `MOSI` in, `MISO` out |
| To the power stage | `PWM_out` (masked PWM to the LM5106), `En` (LM5106 enable), `latch_out` (trip into the shared latch), `switch_supply` |
| Status | `PGOOD`, `Green_LED`, `pgood_LED`, `Red_LED1`–`Red_LED3` |

There is no OVP input: the analog OVP comparator trips the shared latch directly, and the supervisor infers an overvoltage trip from `latch_stat` going high without its own `latch_out`.

`MISO` is a plain output: it carries read data during a read's data phase and is held low at every other time. In the SPI-less build (`TELEMETRY_EN = 0`) `MOSI`, `SCK` and `CS_n` are unused and `MISO` is tied low.

The indicators (`fault_LED`) show the present state, not the history:

| LED | Lit when |
|---|---|
| `Green_LED` | soft start or regulating, with no OTP, UVLO, latch or latch trip present |
| `pgood_LED` | `PGOOD` |
| `Red_LED1` | solid on a latch (`latch_stat` or `latch_out`); blinking at 125 ms while strikes are outstanding. Green and `Red_LED1` are both lit during a clean-run window: the board is running with strikes still counted |
| `Red_LED2` | over-temperature |
| `Red_LED3` | input undervoltage |

> The LTspice symbol `simulations/CPLD_super.asy` predates the RTL and still shows the earlier pinout (I²C, `OVP_trig`, `Fault_LED`); the tables above are the current ones.

### The shared protection latch

`latch_out` / `latch_stat` make the OVP latch a **shared resource rather than an analog-only block**:

- **The analog comparator can trip it** — the existing fast OVP path, unchanged, still independent of the supervisor.
- **The supervisor can also trip it**, via `latch_out`, once the strike counter reaches its limit: a fault that keeps returning after every hiccup retry is shut down hard instead of retried forever.
- **The supervisor reads the latch back** via `latch_stat`, so it knows whether the latch is still set or the user has drained it with the reset button, and sequences a restart accordingly.

One latch with two trip sources and one observer: analog speed where it matters, digital judgement where it matters, and no second disconnect path to keep consistent.

`latch_out` is driven straight from `strike_counter`'s `latch_assert`, which is set-only: an SCR cannot be un-tripped in logic, so nothing but reset clears it. Because `rst_n_pin` is the latch's drain button, the SCR and `latch_assert` always clear together — which is also what lets the fault log tell the two sources apart: an overcurrent reaches the latch only through the strikes, so `latch_stat` high with `latch_assert` low can only be the analog OVP comparator.

### Supervisory state machine

`supervisor.sv` implements the sequencing and fault arbitration. Four states, binary-encoded (two flops):

```
                       enabled, no fault                 SS_done
   reset ---> S_OFF ----------------------> S_SS -------------------> S_RUN
                ^                            |  ^                       |
                |              window_trip_SS |  | hiccup_done          | window_trip
                |                            v  |                       |
                |                           S_HICCUP <------------------+
                |
                +---- from every state: switch or host disabled, OTP, UVLO, latch_stat, latch_assert
```

| State | Power stage | Leaves when |
|---|---|---|
| `S_OFF` | disabled | enabled (switch and host) and no fault asserted → `S_SS` |
| `S_SS` | enabled, ramping | ramp complete → `S_RUN`; overcurrent window → `S_HICCUP`; fault or disable → `S_OFF` |
| `S_RUN` | enabled, regulating | overcurrent window → `S_HICCUP`; fault or disable → `S_OFF` |
| `S_HICCUP` | disabled | cool-down over → `S_SS` (a retry always re-ramps); fault or disable → `S_OFF` |

Over-temperature, undervoltage, the latch (set by either source) or a disable force `S_OFF` from every state. `S_HICCUP` never returns directly to `S_RUN`: a converter that re-enables at full duty into an unresolved fault is how a hiccup mode becomes a destructive oscillation.

**Priority.** In every state the hard conditions are tested first — losing the enable (`en_SW` and `spi_enable` must both be high), `OTP`, `UVLO`, `latch_stat`, `latch_assert` — so no sequencing condition can outrank a shutdown. Then the overcurrent window, then the state's own progress condition (`SS_done`, `hiccup_done`). `latch_assert` also blocks start-up from `S_OFF`, so a strike-latched part cannot restart before the latch is read back; an illegal state encoding goes to `S_OFF` (and the Quartus project sets `SAFE_STATE_MACHINE`).

**Gate enable.** `En = enabled & (S_SS or S_RUN) & ~OTP & ~UVLO & ~latch_stat & ~latch_assert`. The fault terms gate it combinationally as well as through the state, so a trip pulls the gate drive low on the clock it is seen, not a clock later when the FSM has registered `S_OFF`.

**What runs in each state:**

| State | Active blocks |
|---|---|
| `S_OFF` | the S_OFF-only registers (`HICCUP`, `CYC_PER_STEP`, `CLEAN_RUN`) can be changed |
| `S_SS` | `soft_start` ramps; `fault_arbiter` fills the 32-cycle window; `Green_LED` lit |
| `S_RUN` | ceiling held; 16-cycle window; `strike_counter` counts the clean run; `pgood_gen` qualifies; `fault_cause` captures (also in `S_SS`) |
| `S_HICCUP` | a strike is counted on entry; `hiccup_timer` runs; the PWM window and `PGOOD` are cleared |

### Host interface

Built only with `TELEMETRY_EN = 1`: `spi_slave` turns bus frames into register accesses, `reg_file` holds the map. Full timing, bit by bit, is in the headers of `spi_slave.sv` and `reg_file.sv`.

#### Framing and integrity

- **SPI Mode 0** (CPOL = 0, CPHA = 0), MSB first, 4-wire. Frames are half duplex, the framing of the original 3-wire bus, kept so the host protocol did not change when the data line was split.
- **Command byte:** bit 7 = R/W (1 = read), bits 6:0 = start address. The address steps by one per data byte and wraps 0x7F → 0x00; there is no length field — CS rising ends the frame.
- **Write:** `[cmd] [data 0] ... [data N-1] [CRC]`. **Read:** `[cmd] [turnaround] [data from addr] [addr + 1] ...` for as long as the host clocks, with no CRC. The turnaround is a whole byte because MCU SPI peripherals clock whole frames and cannot make a lone ninth clock.
- **CRC-8** over the command and data bytes: polynomial 0x07, init 0x00, MSB first, no reflection, no final XOR. The slave runs the same CRC over every bit from CS falling, CRC byte included, and needs a zero remainder.
- **Nothing commits before the frame is judged.** Write data is staged in `reg_file` and committed only on `integrity_ok`: whole bytes only, at least three (command, data, CRC), CRC zero and no timeout. Anything else — a bad CRC, CS rising mid-byte, a short frame, an SCK that stops for 2 ms — ends in `txn_abort`, commits nothing and adds one to `BUS_ERR` (saturating at 0xFFFF).

#### Keyed writes and clamps

- **Threshold bank** (0x50–0x5A) commits only when the same frame first wrote the write key 0xA7 to `WRITE_KEY` (0x4F) — a burst starting at 0x4F auto-increments into 0x50. A key lives for one frame, and lapses after about 1.3 ms.
- **The whole set is rejected** (`STATUS.write_rejected = 1`, nothing changes) if the key is missing, a three-byte group (`HICCUP`, `CLEAN_RUN`) was written only partly, or an S_OFF-only register (`HICCUP`, `CYC_PER_STEP`, `CLEAN_RUN`) would change while the converter is not in `S_OFF`. Rewriting a register's present value is allowed in any state.
- **Clamps saturate, never reject**, into the range proved safe at design time, so no firmware bug can place a threshold outside it. `MAX_STRIKES` and `MAX_ON` can only be lowered from their defaults.
- **Host disable** needs the disable key: 0xD1 to `DISABLE_KEY` (0x40), then 0 to `CONTROL` bit 0 (0x41), in one frame. Enabling needs no key. The host enable is ANDed with the physical switch in the supervisor; it never overrides the switch.

#### Watchdog

A host that disables the converter and then dies must not hold it off for ever. While `spi_enable` is 0, a host that completes no valid write for 5,000 ms loses the veto: `spi_enable` returns to 1 and `CONTROL.wd_restored` is set. Reads do not count as proof of life; the intended heartbeat is a write to `SCRATCH`, which commits only on a good CRC, so it proves the whole write path. A fresh press of the enable switch also restores `spi_enable`.

#### Register map

Multi-byte values are little-endian (byte 0 = bits 7:0); unlisted addresses read 0x00 and ignore writes.

| Addr | Name | Access | Reset | Contents |
|---|---|---|---|---|
| 0x00 | `PMIC_ID` | R | 0xB5 | identifier, so the host knows which slave answered |
| 0x01 | `VERSION` | R | 0x01 | register-map revision {major, minor}, not the RTL's |
| 0x02 | `CAPABILITY` | R | 0x3D | blocks built in: PWM statistics, writable thresholds, fault record, timestamp, bus-error counter |
| 0x03 | `SCRATCH` | RW | 0x00 | last committed write; the watchdog heartbeat |
| 0x10 | `STATUS` | R | — | {`write_rejected`, `disable_armed`, `spi_enable`, `en_switch`, `latch_state`, `pgood`, `sup_state[1:0]`} |
| 0x11 | `FAULT_FLAGS` | R | — | live {`cp_state`, `otp_state`, `uvlo_state`} |
| 0x12 | `STRIKE_LEVEL` | R | — | strikes outstanding |
| 0x13 | `DUTY_COUNT` | R | — | high time of the previous period, clocks |
| 0x14 | `PREV_PERIOD` | R | — | length of the previous period, clocks |
| 0x15, 0x16 | `FCOUNT_RUN`, `FCOUNT_SS` | R | — | faulted cycles in the trailing 16- and 32-cycle windows |
| 0x18–0x1A | `TIME_0..2` | R | — | `timestamp_ms`, snapshotted at a read's first data byte so a burst read is coherent |
| 0x1B–0x1C | `BUS_ERR_L/H` | R | 0x0000 | aborted frames, saturating |
| 0x1D | `FAULT_CAUSE` | R | — | the fault record: bit 4 OVP (inferred), 3 strike latch, 2 OTP, 1 UVLO, 0 overcurrent; higher bit is higher priority |
| 0x1E–0x20 | `FTIME_0..2` | R | — | time of the episode's first cause; reading 0x20 clears the record |
| 0x40 | `DISABLE_KEY` | RW* | 0 | write 0xD1 to arm a host disable for this frame |
| 0x41 | `CONTROL` | RW* | 0x01 | bit 0 = enable; reads {`wd_restored`, `en_pending`, `disable_armed`, `spi_enable`} |
| 0x4F | `WRITE_KEY` | RW* | 0 | write 0xA7 to unlock the threshold bank for this frame |
| 0x50 | `TRIP_RUN` | RW | 12 | clamp 1–16 |
| 0x51 | `TRIP_SS` | RW | 28 | clamp 1–32 |
| 0x52 | `MAX_STRIKES` | RW | 3 | clamp 1–3 |
| 0x53 | `MAX_ON` | RW | 83 | clamp 12–83 clocks |
| 0x54–0x56 | `HICCUP_0..2` | RW# | 250,000 (5 ms) | clamp 50,000–1,000,000 clocks (1–20 ms) |
| 0x57 | `CYC_PER_STEP` | RW# | 16 | clamp 1–64 |
| 0x58–0x5A | `CLEAN_RUN_0..2` | RW# | 450,000 (1 s) | clamp 45,000–524,287 cycles |

RW\* — the read value is state, not the byte written. RW# — changeable only in `S_OFF`. `sup_state`: `S_OFF` = 00, `S_SS` = 01, `S_RUN` = 10, `S_HICCUP` = 11.

The fault record (`fault_cause`) exists because every fault input is transient: OTP clears as the board cools, UVLO as V_in recovers, and the overcurrent window empties the moment the supervisor leaves `S_RUN`. By the time anyone asks why the converter stopped, the cause is usually gone. The record keeps no order or count, and captures only causes that interrupted operation; its known read-window limitation is listed under *Still open*.

### Verification so far

| What | Status |
|---|---|
| Unit testbenches with bound SVA checkers | 14 modules: `reset_sync`, `input_sync`, `input_debounce`, `pwm_mask`, `soft_start`, `fault_arbiter`, `hiccup_timer`, `strike_counter`, `supervisor`, `pgood_gen`, `timestamp`, `fault_LED`, `pwm_stats`, `fault_cause` — all passing |
| Host interface, cocotb (`tb/telemetry/host_if`) | `spi_slave` + `reg_file`: reference model, scoreboard, constrained-random traffic, covergroups. **Closed:** a 200-run, 40,000-event soak on the current RTL with no failure, 83/83 covergroup bins, every SVA cover hit across soak and directed suite, and an independent audit of every transaction found no anomaly — see [`soak/README.md`](tb/telemetry/host_if/soak/README.md). Since then: directed tests for the cases the random walk stopped reaching when the cocotb version changed its seeding, and the suite now reads INCONCLUSIVE only because the SPI line filters never reach four covers of `input_debounce`'s trace-mined checker (295 of 299 covers hit) |
| Whole supervisor, cocotb (`tb/top/pmic_top`) | `pmic_top` in a board model with a timed supervisor reference model and a top-level checker: directed tests, design-intent edge cases, a constrained-random board walk and covergroups. **Closed:** a 64-run soak with every checker bound, 112/112 covergroup bins, every `pmic_top_sva` cover hit across soak and directed suite, and an independent audit of every event found no anomaly — see [`soak/README.md`](tb/top/pmic_top/soak/README.md) |
| Integration testbench `tb/pmic_top_tb.v` | whole chip through its pins and SPI, self-checking, two scoreboards and 86 coverage bins: 277 checks passing; the SPI-less build 173 checks |
| Converted Verilog | every testbench also runs against the sv2v output, and `rtl-verilog/` is checked to match it code for code |
| Synthesis (yosys, sky130) | about 720 flip-flops, roughly 32,000 µm² of standard cells — an estimate before place and route |
| Lint (`verif_automation/tools/lint`) | 25 house rules over the RTL, checkers and testbenches, including the reset guards on two-edge and multi-edge properties (P4, P5): clean |
| Mutation testing | 4,814 mutants of the 17 modules, 1,553 of them design-aware faults from the agent step, each through a gate before it is kept; 94.9% caught. Of the 246 survivors, 233 are decided equivalent or accepted with a reason; `pmic_top` has 12 gaps still to close and 1 survivor undecided. Per module in [`evidence/mutation/README.md`](verif_automation/evidence/mutation/README.md) |
| Independent checks | shadow models written from each module's contract alone, never its RTL, match the RTL on every clock of their runs for 16 of the 17 modules; checkers extended from the contract (5 modules), from mined traces (15) and from closed mutation gaps (9), each addition gated by lint, a passing run on the real RTL and its cover hit; guarded copies of the two-edge checks that a reset pulse between clock edges would break, in 8 checkers |
| Requirements traceability | 449 requirements in 18 tables, each traced to its checks, the tests that exercise them and the mutants they kill; the first recorded matrix (T1, 2026-12-27) holds 485 links, none confirmed yet |

Commands: `cd sim && make help`; every target is listed with examples in [`COMMANDS.md`](COMMANDS.md). CI runs lint, the full regression on source and converted Verilog, and the SPI-less build on every pull request.

The verification flow beyond the suites — lint, mutation, shadow models, checker expansion, trace mining, traceability — with its commands, results and limits: [`verif_automation/README.md`](verif_automation/README.md).

### Still open

- **Known issues:** the fault log's latch bit is never set in the full design (a latch trip is still visible through the STATUS latch bit and `Red_LED1`, and only a reset clears it); there is no minimum pulse width in `S_RUN`. The two equality-compare bugs - MAX_ON lowered during soft start, and MAX_STRIKES lowered below the strike count - are fixed and covered by the `soft_start` and `strike_counter` checkers. A MAX_ON written in `S_RUN` reaches the gate at the next soft start, by design: the duty ceiling only moves through a ramp, and the held one passed the same downward-only clamp.
- **Known limitation, fault log:** a fault that lands during a host read of the fault record can be lost. Every cause stops the converter on the next clock, and the log only captures while running, so a cause captured after `FAULT_CAUSE` (0x1D) is sent but before the 0x20 byte completes is cleared unseen, and a read clear on a cause's first clock drops it. A latched OVP never shows in the log, because the reset that drains the latch also resets the log. Kept as designed; see the `fault_cause` header.
- **Verification still open:** no property is formally proved; the traceability links are a seeded draft, none confirmed; `pmic_top` has 12 mutation gaps to close, one survivor to decide and no shadow model, and its mutation record, like `reg_file`'s, predates its newest checker sections; no suite applies a reset pulse between two clock edges; five RTL change requests (R2–R6) from `pmic_top`'s gap closure wait on a decision. See the [known limits](verif_automation/README.md#known-limits).
- **Board-level checks** still to do: level translation between the logic and the 5 V comparators and driver, and the effect on the analog loop of re-timing the PWM through the supervisor's clock.
- **Place and route** to be redone once the testbenches are complete.
- **Hardware bring-up** has not started.

---

## LTspice Behavioral Simulation Models

The complete system is modeled in LTspice using switch-based MOSFET abstractions and behavioral voltage/current sources:

### Behavioural models (self-contained — these run out of the box)

- **`behavioural_model_complete.asc`** — Full system integration: oscillator + PWM + compensator + gate drive + protection  
- **`behavioural_model_bare.asc`** — Minimal loop for fast simulation and performance baseline  
- **`compensator_and_plant.asc`** — Open-loop plant + compensator for tuning reference and Bode analysis  
- **`oscillator.asc`** — Standalone 450 kHz timing reference  
- **`OVP_test.asc`** — Overvoltage protection latch and PMOS disconnect behavior  

These use switch-based MOSFET abstractions and behavioural sources, so they simulate fast and depend on nothing outside this repository.

> Vendor `.lib` / `.mod` / `.asy` files are proprietary and excluded by `simulations/.gitignore`, so a device-level model built on real Infineon/TI SPICE models cannot be redistributed here. The behavioural models exist precisely so the loop analysis stays reproducible from a clean clone.

### Digital architecture

- **`digital_architecture.asc`** — Target architecture after moving supervisory and fault-handling logic into a CPLD. See [Digital Supervisor](#digital-supervisor--work-in-progress) above.  
- **`CPLD_super.asy`** — LTspice symbol for the CPLD supervisor block, explicitly un-ignored in `simulations/.gitignore` so the digital schematic stays openable. It predates the RTL and still shows the earlier pinout.

### Plot configurations

`behavioural_model_complete.plt`, `compensator_and_plant.plt`, and `oscillator.plt` are saved LTspice waveform-viewer setups (trace selection, axes, panes). LTspice loads them automatically with the matching `.asc`, so the plots open configured rather than blank.

---

## Component Selection & Optimization

### Automated MOSFET Selection Pipeline

A Python-based tool chain automates MOSFET selection against actual drive conditions rather than relying on manual datasheet review.

#### Setup

```bash
cd Mosfet_extraction_pipeline
pip install -r requirements.txt
cp .env.example .env        # then fill in your API keys
```

The pipeline needs DigiKey, Mouser, and Gemini API credentials; `.env.example` lists every variable the scripts read. The committed `.xlsx` outputs are the result of a completed run, so the analysis below can be inspected without re-running any of it.

#### Pipeline Stages

1. **`digikey_mosScraper.py` / `mouser_mosScrapper.py`**  
   Query supplier APIs for candidate MOSFET part numbers and datasheet links → `excel_sheets/mosfet_urls.xlsx`

2. **`gemini_mosfet_data_extractor.py`**  
   Use Gemini API (with Pydantic-validated structured output and API key rotation) to extract:
   - On-resistance (R_ds(on)) at specified V_GS and I_D  
   - Gate charge (Qg, Qsw)  
   - Switching loss parameters  
   - Package footprint data  

3. **`excel_cleanup.py`**  
   Validate and normalize extracted parameters; handle missing or inconsistent data

4. **`JK_optimiser_HS.py` / `JK_optimiser_LS.py`**  
   Score and rank candidates for high-side and low-side positions:
   - Drive conditions: V_IN = 22 V, V_OUT = 5 V, I_out = 5 A  
   - Metrics: the JK optimisation method builds an objective function from switching loss, conduction loss, thermal margin, and gate-drive headroom  
   - Output is **not a single winner but a frequency sweep** — the top five candidates are re-ranked at each of 29 switching frequencies from 100 kHz to 800 kHz, so the ranking can be read at whatever frequency the design settles on

5. **`check_models.py`**  
   Utility to verify available/callable Gemini models

#### Gate Driver Co-Selection

The optimiser scores driver dissipation (`HS_Driver_Heat_W`) alongside MOSFET loss, so the ranking depends on which driver is assumed. The sweep was therefore run twice — once for the **LM5106** and once for the **TI UCC27282** — producing four matrices:

| Matrix | Position | Assumed driver |
|---|---|---|
| `High_side_frequency_optimization_matrix_LM5106.xlsx` | High side | LM5106 |
| `low_side_frequency_matrix_LM5106.xlsx` | Low side | LM5106 |
| `High_side_frequency_optimization_matrix_UCC27282.xlsx` | High side | UCC27282 |
| `low_side_frequency_matrix_UCC27282.xlsx` | Low side | UCC27282 |

**Rankings at the 450 kHz design point:**

| Position / driver | Rank 1 | Total loss | R_ds(on) | Q_sw |
|---|---|---|---|---|
| High side, LM5106 | onsemi NVMYS9D3N06CL | 0.157 W | 9.2 mΩ | 1.8 nC |
| High side, UCC27282 | onsemi NVMYS9D3N06CL | 0.126 W | 9.2 mΩ | 1.8 nC |
| Low side, LM5106 | Infineon BSC014N04LSI | 0.343 W | 1.45 mΩ | 12 nC |
| Low side, UCC27282 | Infineon IAUZN04S7N032 | 0.139 W | 3.25 mΩ | 5.6 nC |

Two things worth reading off this. First, the high-side winner is **driver-independent** — the same part tops both sweeps, so that choice is robust. Second, the UCC27282 sweeps show materially lower loss, and the low-side ranking changes outright between drivers, which is exactly why driver and MOSFET cannot be chosen independently.

**LM5106 was nevertheless selected**, on integration grounds rather than raw loss: programmable dead-time via an external resistor, bootstrap high-side operation with minimal external parts, and an input range covering the full 10.8–22 V spec. The UCC27282 matrices are retained as the documented alternative — if efficiency later outweighs those conveniences, the analysis for that switch is already done.

#### Output Artifacts

- **`mosfet_urls.xlsx`** — Raw scraped part numbers and datasheet links  
- **`cleaned_mosfets.xlsx`** — Extracted and validated parameters  
- **Four `*_frequency_*matrix_*.xlsx` files** — Ranked candidates with loss analysis, per position and per driver (table above)  

### Passive Component Selection

The output capacitor was selected datasheet-first, with DC-bias and temperature derating applied before the value was used in the plant model. The chosen part is a **Kyocera AVX KGM32LR51E476MU** — 47 µF, X5R, 1210, 25 V.

![MLCC Part Selection](simulations/pictures/MLCC_cap_selection.png)

**Why this part:** X5R dielectric in a 1210 package gives the capacitance density needed at 5 A without an electrolytic, and the 25 V rating leaves headroom over the 22 V maximum input for the pre-regulation stage. Availability and lead time were checked at selection time.

#### Derating — the nameplate value is not the design value

| ESR vs Frequency | DC-Bias Derating | Temperature Derating |
|---|---|---|
| ![ESR vs Frequency](simulations/pictures/KGM32LR51E476MU_output_cap_47uf_ESR.png) | ![DC Bias Derating](simulations/pictures/KGM32LR51E476MU_47uf_output_cap_DCDerating.png) | ![Temperature Derating](simulations/pictures/MLCC_temp_derating_curve.png) |
| **2.94 mΩ at 451 kHz** — near the ESR minimum, which is why the switching frequency lands where it does. Sets the ESR zero in the plant and dominates output ripple. | **−25.6 % at 5 V DC bias.** The 47 µF nameplate is really **≈ 35 µF** at the operating point — a Class II ceramic effect that moves the LC double pole if ignored. | **+3.5 % at 65 °C**, and −13 % at −55 °C. Small compared to DC bias, but it is the term that shifts the pole as the board heats up. |

**Net effective capacitance at the operating point: ≈ 35–36 µF, not 47 µF.** This derated value — not the marked one — is what feeds the plant transfer function used for compensator tuning. Designing against the nameplate would place the LC double pole roughly 16 % low and quietly eat phase margin at crossover.

---

## PCB Design & Layout

`Sync_buck_convertor/Sync_buck_convertor.PrjPcb` is the Altium Designer project containing schematic and PCB layout.

**Note:** Layout has not started. The `.PrjPcb` is currently a project shell — it references no schematic or PCB documents yet, so opening it in Altium gives an empty project. Schematic capture follows once the digital partition is settled, since it determines the CPLD footprint and which analog protection blocks remain on the board.

---

## Repository Structure

Every figure exists twice: a 300 dpi `.png` under `pictures/` (embedded in this README) and a vector `.pdf` under `graphs_or_pdfs/` (for LaTeX/print). Same plots, two formats.

```
Synchronous_buck_PMIC/
├── Mosfet_extraction_pipeline/          # Automated component sourcing
│   ├── digikey_mosScraper.py            # DigiKey API -> candidate part list
│   ├── mouser_mosScrapper.py            # Mouser API  -> candidate part list
│   ├── gemini_mosfet_data_extractor.py  # Datasheet -> structured params (Gemini)
│   ├── excel_cleanup.py                 # Validate / normalise extracted params
│   ├── JK_optimiser_HS.py               # High-side ranking, 100-800 kHz sweep
│   ├── JK_optimiser_LS.py               # Low-side ranking, 100-800 kHz sweep
│   ├── check_models.py                  # Gemini model availability check
│   ├── requirements.txt
│   ├── .env.example                     # API key names (no secrets)
│   └── excel_sheets/
│       ├── mosfet_urls.xlsx                                   # raw scrape
│       ├── cleaned_mosfets.xlsx                               # validated params
│       ├── High_side_frequency_optimization_matrix_LM5106.xlsx
│       ├── low_side_frequency_matrix_LM5106.xlsx
│       ├── High_side_frequency_optimization_matrix_UCC27282.xlsx
│       └── low_side_frequency_matrix_UCC27282.xlsx
│
├── rtl-systemverilog/                   # digital supervisor RTL, SystemVerilog (work in progress)
│   ├── pkg/pmic_types_pkg.sv            # every timing constant, from CLK_HZ and the switching frequency
│   ├── clk_rst/  inputs/                # reset and input synchronisers, debouncer
│   ├── protect/                         # soft start, PWM mask, fault window, hiccup, strikes
│   ├── status/                          # power good, LEDs, timestamp
│   ├── telemetry/                       # SPI slave, register map, fault log, PWM statistics
│   ├── supervisor.sv                    # sequencing + fault arbitration FSM
│   └── pmic_top.sv                      # top level; TELEMETRY_EN selects the SPI-less build
│
├── rtl-verilog/                         # Verilog-2005 copy of each module (make verilog)
│
├── tb/                                  # unit testbenches (*_tb.sv), template, pmic_top_tb.v
├── sva/                                 # bound assertion checkers for the unit testbenches
│
├── verif_automation/                    # verification beyond the handwritten suites
│   ├── tools/                           # deterministic tools: lint now; mutation, contract, traceability planned
│   ├── ai/                              # AI-assisted verification: agent tasks and run scripts
│   └── evidence/                        # dated results, AI run ledger, RTL change requests
│
├── sim/
│   ├── Makefile                         # TESTBENCHES list; make help lists every target
│   ├── mk/                              # the Makefile by topic
│   └── scripts/                         # run, report and conversion scripts
│
├── Build/                               # sv2v output (pmic_full.v) and synthesis records
├── quartus/  fpga/                      # CPLD / FPGA projects
├── COMMANDS.md                          # every make command, with examples
│
├── Sync_buck_convertor/                 # Altium PCB project (layout not started)
│   └── Sync_buck_convertor.PrjPcb
│
├── simulations/
│   ├── behavioural_model_complete.asc   # full system, behavioural
│   ├── behavioural_model_bare.asc       # minimal loop, fast sim
│   ├── compensator_and_plant.asc        # open-loop Bode reference
│   ├── oscillator.asc                   # 450 kHz timing reference
│   ├── OVP_test.asc                     # OVP latch + PMOS disconnect
│   ├── digital_architecture.asc         # target CPLD-supervised architecture
│   ├── CPLD_super.asy                   # CPLD supervisor symbol
│   ├── *.plt                            # saved LTspice plot configurations
│   │
│   ├── MATLAB_code/
│   │   ├── Compensator_tuner_results_and_interpretations.m   # plotting/margins
│   │   ├── Compensator_tuning_session_very_light_load_uA.mat
│   │   ├── Compensator_tuning_session_light_load_(100ma).mat
│   │   ├── Compensator_tuning_session_heavy_load_(5A).mat
│   │   └── Compensator_tuning_session_old.mat                # superseded design
│   │
│   ├── pictures/                        # circuit schematics + PNG analysis plots
│   │   ├── Heavy_loads_5A/              # 5 analysis plots at 5 A
│   │   ├── Light_loads_100mA/           # 5 analysis plots at 100 mA
│   │   ├── Very_light_load_uA/          # 5 analysis plots at uA
│   │   ├── old_vernon_k_tuner_results/  # 5 plots, superseded K-factor design
│   │   ├── Plant.png  Oscillator.png  compensator.png
│   │   ├── Soft_start.png  SCP_OCP.png  OTP.png  OVP.png
│   │   ├── MLCC_cap_selection.png                            # part selection
│   │   ├── MLCC_temp_derating_curve.png                      # temp derating
│   │   ├── KGM32LR51E476MU_output_cap_47uf_ESR.png           # ESR vs freq
│   │   └── KGM32LR51E476MU_47uf_output_cap_DCDerating.png    # DC-bias derating
│   │
│   └── graphs_or_pdfs/                  # vector PDFs (LaTeX) + LTspice captures
│       ├── heavy_load_5A/               # 5 PDF plots at 5 A
│       ├── light_load_100mA/            # 5 PDF plots at 100 mA
│       ├── very_light_load_uA/          # 5 PDF plots at uA
│       ├── old_vernon_k_tuner/          # superseded set + LTspice AC sweeps
│       ├── vout_heavy_load.png          # output voltage waveform
│       ├── switch_node.png              # switch node waveform
│       └── pgood_working.png            # power good waveform
│
├── LICENSE                              # MIT (code / scripts)
├── LICENSE-CERN-OHL-P-2.0.txt           # CERN-OHL-P (hardware)
└── CONTRIBUTING.md
```

---

## Design Methodology & Tools

- **LTspice** — Behavioral simulation and behavioral model for compensator tuning verification  
- **MATLAB** — Plant transfer function analysis, Type III compensator synthesis, Bode and transient analysis  
- **Altium Designer** — Schematic capture, PCB layout, DRC, and design rule enforcement  
- **Python** — MOSFET data extraction pipeline, Excel automation, component optimization, and ranking algorithms  
- **Verilator + Icarus Verilog** — digital supervisor simulation and lint; **sv2v** for the Verilog-2005 copy; **yosys** for synthesis; GTKWave for waveforms  

---

## Key Design Considerations

### Multi-Load Compensator Optimization

A Type III compensator optimised only at nominal load can suffer instability or poor transient response at light or heavy loads — this is not hypothetical here, it is what the first iteration of this design actually did (±15 A inductor ringing at light load; see [Design History](#design-history-why-the-compensator-was-retuned)). The current design tunes against three operating points spanning five decades of load current (µA, 100 mA, 5 A) and verifies margins at each: **19.2–19.3 dB gain margin, 61.9–63.9° phase margin, crossover at ~56 kHz.** The tight spread across load is the actual result — the loop behaves the same at 5 A as it does at no load.

### Valley Current Sensing

Valley current sensing (detecting the minimum inductor current each cycle) offers advantages over peak-current sensing:

- **Accuracy:** Cycle-by-cycle limiting independent of inductor DCR variation  
- **Integration:** Natural integration into the PWM feedback loop  
- **Simplicity:** Reduced component count vs. dedicated peak-current comparators  

The implementation uses an INA181 current-sense amplifier and TLV3501 comparator with hysteresis to prevent oscillation near zero-current transitions.

### Gate Driver & Bootstrap Considerations

The LM5106 was selected for these integration properties, over the lower-loss UCC27282 — see [Gate Driver Co-Selection](#gate-driver-co-selection) for the loss comparison behind that trade:

- **Robustness:** High/low-side bootstrap operation with minimal external components  
- **Programmability:** Adjustable dead-time insertion via external resistor network  
- **Wide Range:** Input voltage tolerance (10.8–22 V spans full LM5106 operating range)  
- **Flexibility:** Discrete gate drive control without additional level shifters  

---

## Future Development

Design notes and optimization opportunities are tracked in the LTspice schematics. Planned enhancements include:

- **Digital supervisor** — *in progress*; RTL for every block exists, unit testbenches and the open issues are being worked through, then place and route and hardware bring-up (see [Digital Supervisor](#digital-supervisor--work-in-progress))  
- **Discontinuous/boundary-conduction mode** — planned DEM/ZCD-based mode switching for improved light-load efficiency  
- **PCB parasitic optimization** — gate drive loop inductance reduction, power plane integrity analysis  
- **Thermal analysis** — MOSFET junction temperature modeling under representative load profiles  
- **Hardware validation** — measured efficiency curves and transient performance characterization  

---

## Contribution Policy

This repository is maintained as a static technical portfolio. Issues documenting critical errors or technical corrections are welcome. Pull requests are not being accepted at this time. For details, see `CONTRIBUTING.md`.

---

## License

- **Code** (Python, MATLAB, scripts): **MIT License** — see `LICENSE`  
- **Hardware Design** (schematics, PCB layout): **CERN Open Hardware License v2** — see `LICENSE-CERN-OHL-P-2.0.txt`  

Both licenses are included in the repository root.

---

## Questions & Engagement

For technical questions or design discussions, open an issue. Thank you for exploring this project.
