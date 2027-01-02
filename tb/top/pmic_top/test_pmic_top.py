#
# Filename:         test_pmic_top.py
#
# File Description: cocotb tests for the whole supervisor (pmic_top through
#                   pmic_top_harness), acting as the board and the host MCU.
#                   Each test drives board events - the switch, the fault
#                   comparators, an overcurrent, the analog OVP trip, the
#                   reset button, host commands over SPI - into the harness
#                   and the supervisor model together, waits each event's
#                   settle time, and compares every status pin and STATUS
#                   with the model. The bound checkers (pmic_top_sva and every
#                   block's own) run underneath throughout.
#
#                   Tests:
#                     reset_is_safe                 fail-safe outputs in and after reset
#                     power_up_to_run_and_pgood     switch on, ramp, S_RUN, PGOOD
#                     pwm_passed_and_capped         gate pulse = modulator pulse, cut at MAX_ON
#                     overcurrent_hiccup_and_retry  one trip: hiccup, retry, strike held
#                     persistent_overcurrent_latches  strikes to the latch, no restart, reset recovers
#                     otp_and_uvlo_stop_and_recover each fault from S_RUN and back
#                     host_disable_and_enable       keyed disable, enable, over SPI
#                     analog_ovp_trip               the SCR tripped by the board, not the CPLD
#                     switch_off_and_on             the physical switch
#                     strikes_clear_after_clean_run a strike forgotten after the clean window
#
#                   Design-intent edge cases - what the blocks' contracts
#                   imply once they are wired together, tested at the pins:
#                     window_thresholds_exact       11 of 16 never trips in S_RUN, 12 does;
#                                                   26 of 32 never trips in S_SS, 28 does
#                     overcurrent_seen_above_ceiling  a modulator pulse longer than its own
#                                                   low phase: the valley sample lands in
#                                                   pwm_mask's cut, so the fault is seen
#                     hiccup_backoff_doubles        trip latency, then 2 ms and 4 ms
#                                                   cool-downs, then the latch
#                     strikes_survive_stops         host and OTP stops do not launder strikes;
#                                                   three separate episodes latch
#                     max_strikes_lowered_live      a limit below the count acts on the
#                                                   next hiccup, not at once; 0 clamps to 1
#                     max_on_lowered_while_running  MAX_ON lowered in S_RUN reaches the gate at
#                                                   the next soft start, not before
#                     fault_during_hiccup           UVLO or a host disable mid-cool-down
#                                                   ends in S_OFF, strike kept, no retry
#                     short_glitches_filtered       sub-debounce OTP/UVLO pulses, chatter, a
#                                                   switch drop-out, a short fault release
#                     modulator_stall               soft start waits on switching cycles; a
#                                                   stuck-high modulator gets one capped pulse
#                     reset_mid_run                 safe at once, config lost, restart on
#                                                   the reset timers
#                     latched_and_faulted_while_off OVP and OTP before the switch: never
#                                                   starts; reset clears the SCR, not OTP
#
#                   random_walk is the constrained-random test: see its
#                   docstring.
#
#                   Every test but reset_is_safe programs short timers over
#                   SPI, so in the reduced build (TELEMETRY_EN=0, no SPI) only
#                   reset_is_safe runs; the others are skipped.
#
# Global variables: None

import cocotb
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge, Timer
from cocotb.utils import get_sim_time

from supervisor_model import SupervisorModel, S_OFF, S_SS, S_RUN
from board import (TELEMETRY, start, press_reset_button, configure_fast_timers, set_knob, pulse_knob,
                   host_disable, host_enable, measure_pulse, check, check_sva, wait_ms, settle,
                   glitch_knob, trip_once, edge_within, write_live_thresholds, read_register,
                   ADDR_STRIKE_LEVEL)
from host_if_constants import ADDR_STATUS
from top_constants import (OSC_ON_NOMINAL, OSC_ON_ABOVE_CEILING, OSC_ON_NEAR_FULL, MAX_ON_COUNTS,
                           MIN_ON_COUNTS, SETTLE_START_MS, SETTLE_PGOOD_MS, SETTLE_FAULT_MS,
                           SETTLE_HICCUP_MS, SETTLE_LATCH_MS, FAST_CLEAN_RUN_MS, FAST_HICCUP_MS,
                           TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, WINDOW_RUN, CYCLE_MS,
                           CLK_PERIOD_NS, PGOOD_DELAY_EXACT_MS, FAULT_ASSERT_MS,
                           FAULT_RELEASE_MS, SWITCH_DEBOUNCE_MS, DEFAULT_CYCLES_PER_STEP,
                           MAX_STRIKES)

# ADDR_*: reg_file thresholds read back by the edge-case tests
ADDR_MAX_STRIKES, ADDR_MAX_ON, ADDR_HICCUP, ADDR_CYC_PER_STEP, ADDR_CLEAN_RUN = 0x52, 0x53, 0x54, 0x57, 0x58


def ms_clocks(ms):

    """
    Purpose: Milliseconds as a whole number of supervisor clocks.
    """
    return int(ms * 1_000_000 / CLK_PERIOD_NS)


async def bring_up(dut, model, pgood=True):

    """
    Purpose: From reset to a settled S_RUN: program the fast timers, turn the
             switch on, wait out the debounce and ramp - and, if asked, the
             PGOOD qualification. Checked against the model at each stop.
    """
    await configure_fast_timers(dut, model)
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    if pgood:
        await wait_ms(dut, model, SETTLE_PGOOD_MS)
        await check(dut, model, pgood_settled=True)


@cocotb.test()
async def reset_is_safe(dut):

    """
    Purpose: In reset every power-stage output is low. Out of reset the fault
             flags start asserted (their debouncers reset to the fail-safe
             value), so the OTP and UVLO LEDs show until the 200 us release,
             and the converter stays off with the switch off.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)

    await ClockCycles(dut.clk, 50)
    for pin in ["En", "PWM_out", "latch_out", "PGOOD"]:
        assert int(getattr(dut, pin).value) == 0, f"{pin} high just after reset"
    assert int(dut.Red_LED2.value) == 1, "Red_LED2 should show the fail-safe OTP flag after reset"
    assert int(dut.Red_LED3.value) == 1, "Red_LED3 should show the fail-safe UVLO flag after reset"

    await wait_ms(dut, model, 1)
    await check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def power_up_to_run_and_pgood(dut):

    """
    Purpose: Switch on: after the 20 ms debounce and the ramp the converter is
             in S_RUN with En and the green LED on; after the 9 ms PGOOD
             qualification PGOOD, pgood_LED and switch_supply follow. A rail
             that leaves its window drops PGOOD at once and regains it only
             after a new qualification.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model)

    await set_knob(dut, model, "PGOOD_comp", 0)
    await wait_ms(dut, model, 0.1)
    await check(dut, model)
    await set_knob(dut, model, "PGOOD_comp", 1)
    await wait_ms(dut, model, 1)
    await check(dut, model, pgood_settled=False)
    await wait_ms(dut, model, SETTLE_PGOOD_MS)
    await check(dut, model, pgood_settled=True)

    # PGOOD_comp is not debounced (pmic_top): a single-clock drop-out of the
    # rail comparator drops PGOOD at once, and the full 9 ms qualification
    # starts again - still low 1 ms before it ends, high after
    await FallingEdge(dut.clk)
    dut.PGOOD_comp.value = 0
    model.set_pgood_comp(0)
    await FallingEdge(dut.clk)
    dut.PGOOD_comp.value = 1
    model.set_pgood_comp(1)
    await ClockCycles(dut.clk, 5)
    assert int(dut.PGOOD.value) == 0, "PGOOD survived a one-clock rail drop-out"
    await wait_ms(dut, model, PGOOD_DELAY_EXACT_MS - 1)
    await check(dut, model)
    await wait_ms(dut, model, 2)
    await check(dut, model)
    assert int(dut.PGOOD.value) == 1, "PGOOD did not requalify"

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def pwm_passed_and_capped(dut):

    """
    Purpose: In S_RUN the gate pulse is the modulator's pulse, delayed but the
             same width, while it is under the ceiling; a modulator pulse
             longer than MAX_ON is cut to MAX_ON + 1 clocks (pwm_mask's
             documented offset).
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    modulator = await measure_pulse(dut, "Osc_in")
    width     = await measure_pulse(dut, "PWM_out")
    assert modulator == OSC_ON_NOMINAL, f"modulator pulse {modulator} clocks, set to {OSC_ON_NOMINAL}"
    assert width == modulator, f"PWM_out pulse {width} clocks, modulator {modulator}"

    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
    await ClockCycles(dut.clk, 300)
    width = await measure_pulse(dut, "PWM_out")
    assert width == MAX_ON_COUNTS + 1, f"PWM_out pulse {width} clocks, ceiling {MAX_ON_COUNTS} + 1"

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def overcurrent_hiccup_and_retry(dut):

    """
    Purpose: An overcurrent long enough to trip the window once, then gone:
             the converter hiccups, retries through soft start and returns to
             S_RUN with one strike outstanding (Red_LED1 blinking, not solid).
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await pulse_knob(dut, "overcurrent", 5_000)        # 100 us: past the 12-of-16 trip
    model.overcurrent_trip()
    await wait_ms(dut, model, SETTLE_HICCUP_MS)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def persistent_overcurrent_latches(dut):

    """
    Purpose: An overcurrent that never clears: three strikes, the latch trips,
             the converter stays off with Red_LED1 solid, and neither clearing
             the fault nor cycling the switch restarts it. Only the reset
             button (which drains the SCR) brings it back.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await wait_ms(dut, model, SETTLE_LATCH_MS)
    await check(dut, model)

    await set_knob(dut, model, "overcurrent", 0)
    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)

    await press_reset_button(dut, model)
    await bring_up(dut, model, pgood=False)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def otp_and_uvlo_stop_and_recover(dut):

    """
    Purpose: Over-temperature, then undervoltage, each from S_RUN: the
             converter stops and the matching red LED lights; when the fault
             clears it ramps back to S_RUN with no strike taken.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    for knob in ["OTP_trig", "UVLO_trig"]:
        dut._log.info(f"fault: {knob}")
        await set_knob(dut, model, knob, 1)
        await wait_ms(dut, model, SETTLE_FAULT_MS)
        await check(dut, model)
        await set_knob(dut, model, knob, 0)
        await wait_ms(dut, model, SETTLE_FAULT_MS)
        await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def host_disable_and_enable(dut):

    """
    Purpose: The host vetoes the converter with a keyed disable over SPI and
             releases it with a plain enable; the converter follows. Then the
             physical switch's precedence: with the host's disable in force,
             switching off and on again re-enables the host enable and starts
             the converter.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await host_disable(dut, model)
    await wait_ms(dut, model, 0.1)
    await check(dut, model)
    await host_enable(dut, model)
    await wait_ms(dut, model, 1)
    await check(dut, model)

    # the physical switch outranks the host: turning it on cancels a host
    # disable (reg_file applies en_switch_rise last), so the converter starts
    await host_disable(dut, model)
    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    assert not model.host_enable
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)
    assert model.host_enable and model.state() == S_RUN

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def analog_ovp_trip(dut):

    """
    Purpose: The analog OVP comparator trips the SCR directly. The CPLD did
             not trip it, so latch_out stays low; the latch read-back stops
             the converter and Red_LED1 is solid. The reset button recovers.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await pulse_knob(dut, "ovp_trip", 10)
    model.ovp_trip()
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)

    await press_reset_button(dut, model)
    await bring_up(dut, model, pgood=False)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def switch_off_and_on(dut):

    """
    Purpose: The physical switch stops the converter after its debounce, and
             restarts it through soft start.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def strikes_clear_after_clean_run(dut):

    """
    Purpose: One strike, then a fault-free run longer than the clean-run
             window (100 ms with the fast timers): the strike level returns to
             zero and Red_LED1 stops blinking. Slow: about 105 ms simulated.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await pulse_knob(dut, "overcurrent", 5_000)
    model.overcurrent_trip()
    await wait_ms(dut, model, SETTLE_HICCUP_MS)
    await check(dut, model)

    await wait_ms(dut, model, FAST_CLEAN_RUN_MS + 5)
    await check(dut, model, pgood_settled=True)

    await check_sva(dut, failures_before)


# ==============================================================================
# Design-intent edge cases
# ==============================================================================

@cocotb.test(skip=not TELEMETRY)
async def window_thresholds_exact(dut):

    """
    Purpose: The overcurrent windows at their thresholds, end to end through
             the valley comparator, the blanked sample and the window count.
             oc_per16 faults the first N cycles of every 16, so every 16-cycle
             window holds exactly N and every 32-cycle window 2N.
             S_RUN (12 of 16): 11 runs on indefinitely, 12 trips.
             S_SS  (28 of 32): 13 per 16 (26 of 32) ramps through, 14 (28)
             trips. For the soft-start half TRIP_RUN is raised to 16, so the
             pattern cannot trip the run window instead, and each attempt
             starts a fresh ramp with a host disable / enable.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    dut.oc_per16.value = TRIP_RUN_DEFAULT - 1
    await wait_ms(dut, model, 2)                          # ~900 cycles
    await check(dut, model)
    assert model.strikes == 0

    dut.oc_per16.value = TRIP_RUN_DEFAULT
    model.overcurrent_trip()
    await ClockCycles(dut.clk, ms_clocks(0.1))            # 45 cycles: one window is 16
    dut.oc_per16.value = 0
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 1

    await write_live_thresholds(dut, trip_run=WINDOW_RUN)
    for per16 in [TRIP_SS_DEFAULT // 2 - 1, TRIP_SS_DEFAULT // 2]:
        dut._log.info(f"soft start with {per16} of every 16 cycles faulted")
        await host_disable(dut, model)
        await wait_ms(dut, model, 0.1)
        dut.oc_per16.value = per16
        await host_enable(dut, model)
        if 2 * per16 >= TRIP_SS_DEFAULT:
            model.overcurrent_trip()
        await ClockCycles(dut.clk, ms_clocks(0.12))       # 54 of the ~71 ramp cycles
        dut.oc_per16.value = 0
        await settle(dut, model, 0.5)
        await check(dut, model)
    assert model.strikes == 2

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def overcurrent_seen_above_ceiling(dut):

    """
    Purpose: A modulator pulse of 108 of 111 clocks leaves only 3 clocks of
             its own low phase - shorter than fault_arbiter's 5-clock
             lookback, so the valley sample falls inside the modulator's
             pulse. pwm_mask has already cut the gate at MAX_ON, though, and
             the low-side FET conducts from the cut: the sample must still
             see an overcurrent there, and trip.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    dut.osc_on_clks.value = OSC_ON_NEAR_FULL
    await ClockCycles(dut.clk, 300)
    width = await measure_pulse(dut, "PWM_out")
    assert width == MAX_ON_COUNTS + 1, f"PWM_out pulse {width} clocks, ceiling {MAX_ON_COUNTS} + 1"

    await trip_once(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 1

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def hiccup_backoff_doubles(dut):

    """
    Purpose: A persistent overcurrent, timed at the pins. The first trip
             comes within the run window's threshold count of cycles; each
             cool-down is the base doubled per strike - 2 ms, then 4 ms with
             the 1 ms base (the level after the increment); the third entry
             trips the latch and En never returns.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await set_knob(dut, model, "overcurrent", 1)
    onset = get_sim_time("ns") / 1_000_000
    first_trip = await edge_within(dut, "En", rising=False, timeout_ms=1)
    assert first_trip is not None, "no trip within 1 ms of a persistent overcurrent"
    latency_cycles = (first_trip - onset) / CYCLE_MS
    assert latency_cycles <= TRIP_RUN_DEFAULT + 2, f"trip took {latency_cycles:.1f} cycles"

    trip = first_trip
    for level in [1, 2]:
        retry = await edge_within(dut, "En", rising=True, timeout_ms=10)
        assert retry is not None, f"no retry after strike {level}"
        off_ms = retry - trip
        wanted = FAST_HICCUP_MS * (1 << level)
        assert abs(off_ms - wanted) < 0.01, f"cool-down {off_ms:.4f} ms at strike {level}, wanted {wanted} ms"
        trip = await edge_within(dut, "En", rising=False, timeout_ms=1)
        assert trip is not None, f"retry after strike {level} did not trip again"

    assert await edge_within(dut, "En", rising=True, timeout_ms=10) is None, "En returned after the latch"
    model.persistent_overcurrent()
    await set_knob(dut, model, "overcurrent", 0)
    await check(dut, model)
    assert model.latch_out == 1

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def strikes_survive_stops(dut):

    """
    Purpose: Strikes are cleared only by a clean run or a reset. Stopping the
             converter - a host disable, an over-temperature - and starting
             it again must not launder them, or a failing converter could be
             cycled forever. Three separate episodes, each followed by a stop
             and a restart, therefore end in the latch.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await trip_once(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)

    await host_disable(dut, model)
    await wait_ms(dut, model, 0.2)
    await check(dut, model)
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 1

    await trip_once(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)

    await set_knob(dut, model, "OTP_trig", 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    await set_knob(dut, model, "OTP_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    assert model.strikes == 2

    assert await trip_once(dut, model) == 0
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    assert model.latch_out == 1

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def max_strikes_lowered_live(dut):

    """
    Purpose: MAX_STRIKES is live but acts only at a hiccup entry. With one
             strike outstanding the host writes 0: reg_file clamps it to 1,
             the converter keeps running (a limit below the count does not
             latch by itself), and the next trip - strike 2, past the limit -
             latches at once rather than retrying.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await trip_once(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)

    await write_live_thresholds(dut, max_strikes=0)
    model.set_max_strikes(0)
    readback = await read_register(dut, ADDR_MAX_STRIKES)
    assert readback == 1, f"MAX_STRIKES read back {readback} after writing 0, wanted the clamp 1"
    await wait_ms(dut, model, 1)
    await check(dut, model)

    assert await trip_once(dut, model) == 0
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    assert model.latch_out == 1 and model.strikes == 2

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def max_on_lowered_while_running(dut):

    """
    Purpose: When a live MAX_ON write reaches the gate. reg_file commits it at
             once and reads it back, but soft_start copies the limit into the
             gate ceiling only while ramping: lowered in S_RUN, the gate keeps
             the ceiling the last ramp reached until the next soft start, and
             is cut at the new limit (+1) from then on. Deliberate - the duty
             ceiling only moves through a ramp, never under a regulating loop
             - and safe, since the held ceiling passed the same downward-only
             clamp. Pinned here so a change to either half is caught.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
    await ClockCycles(dut.clk, 300)
    width = await measure_pulse(dut, "PWM_out")
    assert width == MAX_ON_COUNTS + 1

    new_max_on = 40
    await write_live_thresholds(dut, max_on=new_max_on)
    readback = await read_register(dut, ADDR_MAX_ON)
    assert readback == new_max_on, f"MAX_ON read back {readback}, wrote {new_max_on}"
    await ClockCycles(dut.clk, 300)
    width_live = await measure_pulse(dut, "PWM_out")
    assert width_live == MAX_ON_COUNTS + 1, \
        f"MAX_ON lowered in S_RUN: gate cut at {width_live} clocks, wanted the held " \
        f"ceiling {MAX_ON_COUNTS} + 1 until the next soft start"
    await check(dut, model)

    await host_disable(dut, model)
    await wait_ms(dut, model, 0.1)
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    width_restarted = await measure_pulse(dut, "PWM_out")
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    assert width_restarted == new_max_on + 1, \
        f"after the next soft start PWM_out pulse {width_restarted} clocks, wanted {new_max_on} + 1"

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def fault_during_hiccup(dut):

    """
    Purpose: A hard stop that arrives during the cool-down wins over the
             retry: UVLO raised just after a trip (it qualifies 1 ms later,
             inside the 2 ms cool-down) leaves the converter in S_OFF - En
             never rises while it is held - with the strike kept. The same
             for a host disable sent during the cool-down. Each recovers
             through a fresh soft start.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    model.overcurrent_trip()
    await set_knob(dut, model, "UVLO_trig", 1)
    await ClockCycles(dut.clk, 5_000)
    dut.overcurrent.value = 0
    assert await edge_within(dut, "En", rising=True, timeout_ms=3 * FAST_HICCUP_MS) is None, \
        "the converter retried although UVLO qualified during the cool-down"
    await check(dut, model)
    await set_knob(dut, model, "UVLO_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    assert model.strikes == 1

    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    model.overcurrent_trip()
    await ClockCycles(dut.clk, 5_000)
    dut.overcurrent.value = 0
    await host_disable(dut, model)
    assert await edge_within(dut, "En", rising=True, timeout_ms=5 * FAST_HICCUP_MS) is None, \
        "the converter retried although the host disabled it during the cool-down"
    await check(dut, model)
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 2

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def short_glitches_filtered(dut):

    """
    Purpose: The debouncers' design intent at the pins - a healthy board is
             never shut down by a glitch, at the price of reacting late:
               - OTP and UVLO pulses of 0.8 ms (assert needs 1 ms) do nothing;
               - OTP chattering 0.9 ms on / 0.05 ms off never asserts: the
                 disagreement counter restarts at every drop-out;
               - a 15 ms switch drop-out (the switch needs 20 ms) does nothing;
               - an asserted OTP that drops for 0.1 ms (release needs
                 0.2 ms) keeps the converter off.
             None of these is told to the model, so every check expects the
             board unchanged.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    for knob in ["OTP_trig", "UVLO_trig"]:
        await glitch_knob(dut, knob, 1, ms_clocks(0.8 * FAULT_ASSERT_MS))
        await wait_ms(dut, model, 0.5)
        await check(dut, model)

    for _ in range(4):
        await glitch_knob(dut, "OTP_trig", 1, ms_clocks(0.9 * FAULT_ASSERT_MS))
        await ClockCycles(dut.clk, ms_clocks(0.05))
    await wait_ms(dut, model, 0.5)
    await check(dut, model)

    await glitch_knob(dut, "en_from_switch", 0, ms_clocks(0.75 * SWITCH_DEBOUNCE_MS))
    await wait_ms(dut, model, 1)
    await check(dut, model)

    await set_knob(dut, model, "OTP_trig", 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    await glitch_knob(dut, "OTP_trig", 0, ms_clocks(0.5 * FAULT_RELEASE_MS))
    await wait_ms(dut, model, 0.5)
    await check(dut, model)
    await set_knob(dut, model, "OTP_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def modulator_stall(dut):

    """
    Purpose: Soft start, PGOOD and the clean-run window count switching
             cycles, not time. With the modulator stopped the converter is
             enabled into S_SS and waits there - En high, no gate pulse, no
             PGOOD - and finishes the ramp once the modulator runs. A
             modulator stuck HIGH in S_RUN gets one pulse cut at MAX_ON + 1,
             then no gate drive at all until it falls.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    dut.osc_on_clks.value = 0
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SETTLE_START_MS)
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3} with the modulator stopped, wanted S_SS"
    assert int(dut.En.value) == 1 and int(dut.PWM_out.value) == 0 and int(dut.PGOOD.value) == 0

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    model.ramp_restarted()
    await settle(dut, model, 0.5)
    await check(dut, model)

    await FallingEdge(dut.Osc_in)
    await ClockCycles(dut.clk, 10)                        # inside the low phase
    dut.osc_on_clks.value = 255                           # above the period: always high
    width = await measure_pulse(dut, "PWM_out")
    assert width == MAX_ON_COUNTS + 1, f"stuck-high modulator gave a {width}-clock pulse"
    assert await edge_within(dut, "PWM_out", rising=True, timeout_ms=0.1) is None, \
        "PWM_out pulsed again while the modulator was stuck high"
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await ClockCycles(dut.clk, 300)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def reset_mid_run(dut):

    """
    Purpose: The reset button while running with a strike outstanding: the
             power stage is off at once, the strike and every programmed
             timer are gone (the S_OFF-only registers read their reset
             values), and - the switch still on - the converter restarts by
             itself after the switch debounce, ramping at the reset rate.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    await trip_once(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)

    await FallingEdge(dut.clk)
    dut.reset_button.value = 1
    await ClockCycles(dut.clk, 3)
    for pin in ["En", "PWM_out", "PGOOD", "latch_out"]:
        assert int(getattr(dut, pin).value) == 0, f"{pin} high 3 clocks into a reset"
    await press_reset_button(dut, model)

    assert await read_register(dut, ADDR_STRIKE_LEVEL) == 0
    assert await read_register(dut, ADDR_HICCUP, 3) == 250_000
    assert await read_register(dut, ADDR_CYC_PER_STEP) == DEFAULT_CYCLES_PER_STEP
    assert await read_register(dut, ADDR_CLEAN_RUN, 3) == 450_000
    await wait_ms(dut, model, 2 * FAULT_RELEASE_MS)       # the fail-safe fault flags release
    await check(dut, model)
    await settle(dut, model, 1)
    await check(dut, model)
    assert model.state() == S_RUN

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def latched_and_faulted_while_off(dut):

    """
    Purpose: Faults that arrive before the converter ever starts. The analog
             OVP trips the SCR and OTP is raised with the switch off; turning
             the switch on starts nothing. The reset button drains the SCR
             but cannot clear a live over-temperature - the OTP flag comes
             out of reset asserted and stays so - and the converter starts
             only when OTP clears.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    await pulse_knob(dut, "ovp_trip", 10)
    model.ovp_trip()
    await set_knob(dut, model, "OTP_trig", 1)
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    assert model.state() == S_OFF and model.scr == 1

    await press_reset_button(dut, model)
    await configure_fast_timers(dut, model)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    assert model.state() == S_OFF and model.scr == 0

    await set_knob(dut, model, "OTP_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    assert model.state() == S_RUN

    await check_sva(dut, failures_before)


# ==============================================================================
# Constrained-random
# ==============================================================================

# EVENT_WEIGHTS: how often random_walk draws each event, before eligibility
EVENT_WEIGHTS = {
    "switch": 2, "otp": 4, "uvlo": 4, "host": 4, "trip": 6, "persist": 2, "ovp": 1,
    "reset": 1, "rail": 3, "wait": 4, "thresholds": 3, "glitch": 3, "fault_in_hiccup": 3,
    "clean_run": 1,
}


@cocotb.test(skip=not TELEMETRY)
async def random_walk(dut):

    """
    Purpose: Constrained-random board history. From a settled S_RUN, draw
             RANDOM_EVENTS events; apply each to the board and the model
             together, wait its settle time, and compare every pin, STATUS
             and STRIKE_LEVEL (check()). Events:
               switch / otp / uvlo / host / rail - toggle that input
               trip            one overcurrent episode (also while off or
                               latched, where it must do nothing)
               persist         an overcurrent that never clears, to the latch
               ovp             the analog OVP trips the SCR
               reset           the reset button, then the fast timers again
               wait            1 to 12 ms of steady board
               thresholds      a live write of TRIP_RUN, TRIP_SS and
                               MAX_STRIKES - raw values, clamped by reg_file
               glitch          a sub-debounce disturbance: against a settled
                               input the board must not change; during that
                               input's own debounce it restarts the count
               fault_in_hiccup a trip, then OTP, UVLO, a host disable, the
                               OVP or the reset button during the cool-down
               clean_run       run past the clean-run window: strikes clear
             persist, fault_in_hiccup and clean_run are drawn only while the
             converter runs (clean_run only with a strike outstanding); a
             latched converter draws reset more often, so the walk does not
             spend itself latched, and a stopped one favours the inputs
             holding it off. Before each event the walk steps clear of
             the clean-run boundary, so no outcome depends on a call the
             model cannot make. Covergroups (top_coverage.py) are sampled
             from the model's view of every event.
             Environment: RANDOM_EVENTS (default 12), RANDOM_CSV (one row per
             event), FCOV_XML (export the covergroups). Replay with the seed
             the log prints.
    """
    import csv
    import os
    import random
    import top_coverage as fcov

    RANDOM_EVENTS = int(os.environ.get("RANDOM_EVENTS", "12"))
    dut._log.info(f"random_walk: {RANDOM_EVENTS} events - to replay this exact run: "
                  f"make replay SEED={cocotb.RANDOM_SEED} EVENTS={RANDOM_EVENTS}")

    csv_path   = os.environ.get("RANDOM_CSV")
    csv_file   = open(csv_path, "w", newline="") if csv_path else None
    csv_writer = csv.writer(csv_file) if csv_file else None
    if csv_writer:
        csv_writer.writerow(["seed", "event", "kind", "note", "condition", "state", "strikes",
                             "max_strikes", "latched", "En", "PGOOD", "switch", "host_enable",
                             "otp", "uvlo", "rail_good", "sim_ms"])

    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    pgood_before = 0
    event_counts = {kind: 0 for kind in EVENT_WEIGHTS}

    def condition():
        if model.latched():
            return "latched"
        return "running" if model.state() == S_RUN else "off"

    def eligible():
        weights = dict(EVENT_WEIGHTS)
        if model.state() != S_RUN:
            for kind in ["persist", "fault_in_hiccup", "clean_run"]:
                weights[kind] = 0
        if not model.strikes:
            weights["clean_run"] = 0
        if model.latched():
            weights["reset"] = 8
        elif model.state() == S_OFF:
            # stopped but not latched: favour the inputs holding it off
            blockers = {"switch": not model.switch, "host": not model.host_enable,
                        "otp": model.otp, "uvlo": model.uvlo}
            for kind, blocking in blockers.items():
                if blocking:
                    weights[kind] *= 3
        return weights

    async def trip_and_sample(stop_from="run"):
        """One overcurrent episode with its coverage; returns the cool-down."""
        running = model.state() == S_RUN
        cool_down = await trip_once(dut, model)
        if running:
            fcov.sample_strike(model.strikes, model.max_strikes, model.latched())
            if model.latched():
                fcov.sample_stop("strike_latch", stop_from)
                fcov.sample_latch("strikes", "running")
            else:
                fcov.sample_recovery("hiccup_retry")
        return cool_down

    for event_number in range(1, RANDOM_EVENTS + 1):
        await wait_ms(dut, model, model.margin_to_certainty())
        weights = eligible()
        kind = random.choices(list(weights), weights=list(weights.values()))[0]
        event_counts[kind] += 1
        before = condition()
        dut._log.info(f"event {event_number}: applying {kind} ({before})")
        fcov.sample_event(kind, before)
        was_running = model.state() == S_RUN
        note = ""

        if kind in ["switch", "otp", "uvlo"]:
            knob  = {"switch": "en_from_switch", "otp": "OTP_trig", "uvlo": "UVLO_trig"}[kind]
            value = 1 - int(getattr(dut, knob).value)
            host_was_disabled = not model.host_enable
            await set_knob(dut, model, knob, value)
            note = f"{knob}={value}"
            await settle(dut, model, SETTLE_START_MS if kind == "switch" else SETTLE_FAULT_MS)
            if was_running and model.state() != S_RUN:
                fcov.sample_stop(kind, "run")
            if not was_running and model.state() == S_RUN:
                fcov.sample_recovery("switch_on" if kind == "switch" else "fault_cleared")
            if kind == "switch" and value and host_was_disabled and model.host_enable:
                fcov.sample_recovery("switch_over_host")

        elif kind == "host":
            if model.host_enable:
                await host_disable(dut, model)
                note = "disable"
            else:
                await host_enable(dut, model)
                note = "enable"
            await settle(dut, model, 0.5)
            if was_running and model.state() != S_RUN:
                fcov.sample_stop("host", "run")
            if not was_running and model.state() == S_RUN:
                fcov.sample_recovery("host_enable")

        elif kind == "trip":
            cool_down = await trip_and_sample()
            note = f"strikes={model.strikes} cool_down={cool_down}ms"
            await settle(dut, model, SETTLE_FAULT_MS if model.latched() else 0.5)

        elif kind == "persist":
            await set_knob(dut, model, "overcurrent", 1)
            strikes_before = model.strikes
            total = 0
            while model.allowed():
                total += await_free_trip(model)
                fcov.sample_strike(model.strikes, model.max_strikes, model.latched())
            fcov.sample_stop("strike_latch", "run")
            fcov.sample_latch("strikes", "running")
            note = f"strikes {strikes_before}->{model.strikes}"
            await wait_ms(dut, model, total + 0.5 * (model.strikes - strikes_before) + SETTLE_FAULT_MS)
            await set_knob(dut, model, "overcurrent", 0)

        elif kind == "ovp":
            await pulse_knob(dut, "ovp_trip", 10)
            model.ovp_trip()
            fcov.sample_latch("ovp", "running" if was_running else "off")
            if was_running:
                fcov.sample_stop("ovp", "run")
            await wait_ms(dut, model, SETTLE_FAULT_MS)

        elif kind == "reset":
            await press_reset_button(dut, model)
            await configure_fast_timers(dut, model)
            if was_running:
                fcov.sample_stop("reset", "run")
            await settle(dut, model, 1)
            if not was_running and model.state() == S_RUN:
                fcov.sample_recovery("reset_button")

        elif kind == "rail":
            value = 1 - model.pgood_comp
            await set_knob(dut, model, "PGOOD_comp", value)
            note = f"PGOOD_comp={value}"
            await wait_ms(dut, model, 0.2)

        elif kind == "wait":
            ms = round(random.uniform(1, 12), 2)
            note = f"{ms}ms"
            await wait_ms(dut, model, ms)

        elif kind == "thresholds":
            trip_run    = random.choice([0, 1, random.randint(2, 15), 16, 17, 255])
            trip_ss     = random.choice([0, 1, random.randint(2, 31), 32, 33, 255])
            max_strikes = random.choice([0, 1, 2, 3, 4, 255])
            await write_live_thresholds(dut, trip_run=trip_run, trip_ss=trip_ss,
                                        max_strikes=max_strikes)
            model.set_max_strikes(max_strikes)
            note = f"trip_run={trip_run} trip_ss={trip_ss} max_strikes={max_strikes}"
            await wait_ms(dut, model, 0.1)

        elif kind == "glitch":
            glitch = random.choice(["otp", "uvlo", "switch"])
            if glitch == "switch":
                knob, level = "en_from_switch", 1 - model.switch
                clocks, name = ms_clocks(0.75 * SWITCH_DEBOUNCE_MS), "switch_blip"
            else:
                knob = "OTP_trig" if glitch == "otp" else "UVLO_trig"
                level = 1 - getattr(model, glitch)
                if level:
                    clocks, name = ms_clocks(0.8 * FAULT_ASSERT_MS), f"{glitch}_pulse"
                else:
                    clocks, name = ms_clocks(0.5 * FAULT_RELEASE_MS), f"{glitch}_dropout"
            started = model.clock()
            await glitch_knob(dut, knob, level, clocks)
            pending = model.glitch(glitch, started, model.clock())
            fcov.sample_glitch(name, pending)
            note = name + (" during a debounce" if pending else "")
            await settle(dut, model, 0.5)

        elif kind == "fault_in_hiccup":
            stop = random.choice(["otp", "uvlo", "host", "ovp", "reset"])
            note = f"trip then {stop}"
            await FallingEdge(dut.clk)
            dut.overcurrent.value = 1
            model.overcurrent_trip()
            fcov.sample_strike(model.strikes, model.max_strikes, model.latched())
            latched_by_trip = model.latched()
            if latched_by_trip:
                fcov.sample_stop("strike_latch", "run")
                fcov.sample_latch("strikes", "running")
            await ClockCycles(dut.clk, 5_000)
            await FallingEdge(dut.clk)
            dut.overcurrent.value = 0
            in_hiccup = not latched_by_trip
            if stop in ["otp", "uvlo"]:
                await set_knob(dut, model, "OTP_trig" if stop == "otp" else "UVLO_trig", 1)
            elif stop == "host":
                await host_disable(dut, model)
            elif stop == "ovp":
                await pulse_knob(dut, "ovp_trip", 10)
                model.ovp_trip()
                fcov.sample_latch("ovp", "running" if in_hiccup else "off")
            else:
                await press_reset_button(dut, model)
                await configure_fast_timers(dut, model)
            if in_hiccup:
                fcov.sample_stop(stop, "hiccup")
            await settle(dut, model, SETTLE_FAULT_MS + 0.5)

        elif kind == "clean_run":
            wanted = model.run_entry + model.clean_run_ms + 1 - model.clock()
            note = f"{wanted:.1f}ms"
            await wait_ms(dut, model, max(wanted, 1))
            fcov.sample_recovery("strikes_forgotten")

        expected = await check(dut, model)

        pgood_now = expected["PGOOD"]
        if pgood_now is not None:
            if pgood_now and not pgood_before:
                fcov.sample_pgood("qualified")
            elif pgood_before and not pgood_now:
                fcov.sample_pgood("rail_drop" if model.state() == S_RUN else "left_run")
            pgood_before = pgood_now

        if csv_writer:
            csv_writer.writerow([cocotb.RANDOM_SEED, event_number, kind, note, before,
                                 expected["state"], model.strikes, model.max_strikes,
                                 int(model.latched()), expected["En"], pgood_now, model.switch,
                                 model.host_enable, model.otp, model.uvlo, model.pgood_comp,
                                 round(model.clock(), 3)])
            csv_file.flush()      # keep every row even if a later event fails the test
        dut._log.info(f"event {event_number}: {kind} {note} -> {condition()}, strikes {model.strikes}")

    dut._log.info(f"random_walk: events drawn per kind: {event_counts}")
    if csv_file:
        csv_file.close()
    fcov.report_coverage(dut._log, os.environ.get("FCOV_XML"))
    await check_sva(dut, failures_before)


def await_free_trip(model):

    """
    Purpose: One trip of a persistent overcurrent, in the model only (the
             board's overcurrent is simply held): the cool-down it costs, plus
             the retry's ramp and the soft-start window filling.
    """
    cool_down = model.overcurrent_trip()
    return cool_down + (model.ramp_ms() if cool_down else 0)


# ==============================================================================
# AI-written tests - gap closure: groups 3, 4, 5, 6 of the pmic_top gap decisions
#
# Everything above this header is the designer's. Below it are the tests added
# by the gap-closure run, each closing one mutation gap through the testbench
# top's ports only: a pause before the first SCK edge, host access with the
# converter disabled or latched, a burst read across the TIME bank, STATUS in
# S_HICCUP. They use the suite's own helpers and the model.
# ==============================================================================

# ADDR_TRIP_RUN, ADDR_TRIP_SS: reg_file live thresholds 0x50-0x53, in write order
ADDR_TRIP_RUN, ADDR_TRIP_SS = 0x50, 0x51
# ADDR_TIME: low byte of the 3-byte timestamp bank (0x18-0x1A)
ADDR_TIME = 0x18
# TIME_BURST_BYTES: a read from STRIKE_LEVEL (0x12) through the last TIME byte -
#                   a burst that begins outside the TIME bank and ends in it
TIME_BURST_BYTES = ADDR_TIME - ADDR_STRIKE_LEVEL + 3
# TIME_TOL_TICKS: timestamp ticks of slack against the straight-line prediction
TIME_TOL_TICKS = 8
# STATUS_STATE_HICCUP: STATUS[1:0] while the supervisor is in S_HICCUP
STATUS_STATE_HICCUP = 3
# HICCUP_BASE_ALT: a hiccup base other than the fast one, in clocks (1.5 ms)
HICCUP_BASE_ALT = 75_000


async def write_off_bank(dut, hiccup_base):

    """
    Purpose: One keyed frame writing the whole bank with the S_OFF-only hiccup
             base set to hiccup_base - every other register at the value
             configure_fast_timers gives it.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
    from board import bytes_le
    from top_constants import FAST_CYCLES_PER_STEP, FAST_CLEAN_RUN

    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
            + bytes_le(hiccup_base, 3) + [FAST_CYCLES_PER_STEP] + bytes_le(FAST_CLEAN_RUN, 3))
    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)


async def expect_thresholds(dut, trip_run, trip_ss, max_strikes, max_on, why):

    """
    Purpose: Read the four live thresholds back and compare them with what was
             written.
    """
    wanted = [(ADDR_TRIP_RUN, trip_run), (ADDR_TRIP_SS, trip_ss),
              (ADDR_MAX_STRIKES, max_strikes), (ADDR_MAX_ON, max_on)]
    for address, value in wanted:
        readback = await read_register(dut, address)
        assert readback == value, f"{why}: register 0x{address:02X} read back {readback}, wrote {value}"


async def read_timestamp(dut, burst):

    """
    Purpose: One timestamp read: the simulation time it started at, and the
             24-bit value. burst=False reads the TIME bank alone (0x18, 3
             bytes); burst=True reads from STRIKE_LEVEL (0x12) through the
             TIME bank in one frame and picks the TIME bytes out of it. Both
             frames have the same address phase, so the first data byte - where
             the snapshot is taken - falls the same time after the start.
    """
    started = get_sim_time("ns")
    if burst:
        raw   = await read_register(dut, ADDR_STRIKE_LEVEL, TIME_BURST_BYTES)
        value = (raw >> (8 * (ADDR_TIME - ADDR_STRIKE_LEVEL))) & 0xFFFFFF
    else:
        value = await read_register(dut, ADDR_TIME, 3)
    return started, value


@cocotb.test(skip=not TELEMETRY)
async def spi_pause_shorter_than_timeout(dut):

    """
    Purpose: Gap group 3. A master that selects the slave and then stalls for
             far less than the 2 ms dead-master timeout must not be aborted: CS_n
             is held low for 100 us and for 1.2 ms before the frame, and the
             frame - a threshold write, then its read-back - must still take
             effect. A slave that times out after 900 clocks (18 us, the
             ms_to_sw_cycles/ms_to_clks mix-up) drops the frame, and the
             read-back shows the old value.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)

    for pause_ms, trip_run in [(0.1, 13), (1.2, 14)]:
        await FallingEdge(dut.clk)
        dut.CS_n.value = 0
        await Timer(int(pause_ms * 1_000_000), units="ns")
        await write_live_thresholds(dut, trip_run=trip_run)
        readback = await read_register(dut, ADDR_TRIP_RUN)
        assert readback == trip_run, \
            f"after a {pause_ms} ms pause with CS_n low TRIP_RUN read back {readback}, wrote {trip_run}"

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def host_access_while_disabled(dut):

    """
    Purpose: Gap group 4. With CONTROL.enable clear (a keyed host disable) the
             host can still write and read back registers: the S_OFF-only bank
             with a new hiccup base, and the live thresholds. Closes the
             group's access-while-disabled half; the read-backs see a write
             that is ignored in that state.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await host_disable(dut, model)
    await wait_ms(dut, model, 0.1)
    await check(dut, model)

    await write_off_bank(dut, HICCUP_BASE_ALT)
    readback = await read_register(dut, ADDR_HICCUP, 3)
    assert readback == HICCUP_BASE_ALT, f"HICCUP read back {readback} while disabled, wrote {HICCUP_BASE_ALT}"

    await write_live_thresholds(dut, trip_run=14, trip_ss=30, max_strikes=MAX_STRIKES, max_on=40)
    await expect_thresholds(dut, 14, 30, MAX_STRIKES, 40, "host disabled")
    await check(dut, model)

    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def host_access_while_latched(dut):

    """
    Purpose: Gap group 4. Once the strike counter has tripped the latch the
             host can still configure the converter: the S_OFF-only bank with a
             new hiccup base and the live thresholds are written and read back.
             A design that ignores host writes in a latched state leaves the old
             values and fails the read-backs.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await wait_ms(dut, model, SETTLE_LATCH_MS)
    await set_knob(dut, model, "overcurrent", 0)
    await check(dut, model)
    assert model.latch_out == 1

    await write_off_bank(dut, HICCUP_BASE_ALT)
    readback = await read_register(dut, ADDR_HICCUP, 3)
    assert readback == HICCUP_BASE_ALT, f"HICCUP read back {readback} while latched, wrote {HICCUP_BASE_ALT}"

    await write_live_thresholds(dut, trip_run=10, trip_ss=20, max_strikes=2, max_on=40)
    model.set_max_strikes(2)
    await expect_thresholds(dut, 10, 20, 2, 40, "latched")
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def timestamp_burst_snapshot(dut):

    """
    Purpose: Gap group 5. The timestamp is frozen at the first data byte of
             every read, whatever address the read starts at. TIME reads and
             bursts from STRIKE_LEVEL through the TIME bank are taken at spaced
             times; a last TIME read 25 ms on fixes the tick length, and every
             read must then lie on the straight line through the first one, to
             within a few ticks. A burst that takes a stale snapshot (only reads
             starting in the TIME bank refresh it), a snapshot taken a clock
             late (the first byte comes from the previous read's) or a snapshot
             released after the first byte falls off the line.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)

    first_ns, first_value = await read_timestamp(dut, False)
    reads = []
    for burst, gap_ms in [(True, 5), (False, 13), (True, 3), (True, 17), (False, 7)]:
        await wait_ms(dut, model, gap_ms)
        started, value = await read_timestamp(dut, burst)
        reads.append((burst, started, value))
    await wait_ms(dut, model, 25)
    last_ns, last_value = await read_timestamp(dut, False)

    assert last_value > first_value, f"timestamp did not advance: {first_value} then {last_value}"
    ns_per_tick = (last_ns - first_ns) / (last_value - first_value)
    dut._log.info(f"timestamp tick: {ns_per_tick:.1f} ns")
    for burst, started, value in reads:
        predicted = first_value + (started - first_ns) / ns_per_tick
        kind = "burst" if burst else "TIME-bank"
        assert abs(value - predicted) <= TIME_TOL_TICKS, \
            f"{kind} read at {started} ns gave timestamp {value}, the snapshot at its first data byte is {predicted:.1f}"

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def status_in_hiccup(dut):

    """
    Purpose: Gap group 6. STATUS read in the middle of a hiccup cool-down shows
             S_HICCUP in its state field - not S_OFF, as a supervisor state
             derived from 'gate driver disabled' would give - with the other
             bits at their sources (no PGOOD, no latch, switch seen, host
             enabled). The read is bracketed by En low, so the converter is
             still cooling down.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await trip_once(dut, model)
    await wait_ms(dut, model, 0.3)
    assert int(dut.En.value) == 0, "En high 0.3 ms after a trip, not in a cool-down"
    status = await read_register(dut, ADDR_STATUS)
    assert int(dut.En.value) == 0, "En high after the STATUS read, the cool-down ended inside it"
    assert status & 0x3 == STATUS_STATE_HICCUP, f"STATUS state {status & 0x3} during the cool-down, wanted S_HICCUP"
    assert (status >> 2) & 1 == 0, "STATUS pgood set during the cool-down"
    assert (status >> 3) & 1 == 0, "STATUS latch set during the cool-down"
    assert (status >> 4) & 1 == 1, "STATUS en_switch clear with the switch on"
    assert (status >> 5) & 1 == 1, "STATUS spi_enable clear with the host enabled"

    await wait_ms(dut, model, SETTLE_HICCUP_MS)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def status_latch_follows_debounced_readback(dut):

    """
    Purpose: Gap group 1 (SCR latch status bit). STATUS[3] reports the debounced
             SCR read-back and nothing else. Two reads inside the read-back's
             debounce window: (a) the analog OVP trips the SCR and STATUS is read
             at once, with En still high (the supervisor has not yet seen the
             latch), so the bit must still be clear - an undebounced latch_stat
             shows it already; (b) a persistent overcurrent runs the strikes out
             and STATUS is read right after the CPLD's own latch_out rises, when
             the read-back is still undebounced - a bit that ORs in latch_out is
             already set. After the debounce the bit is set in both cases.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await pulse_knob(dut, "ovp_trip", 10)
    model.ovp_trip()
    en_before = int(dut.En.value)
    status = await read_register(dut, ADDR_STATUS)
    en_after = int(dut.En.value)
    assert en_before == 1, "En already low when STATUS was read after the OVP trip"
    if en_after == 1:
        assert (status >> 3) & 1 == 0, \
            "STATUS latch set while En is still high: the bit is not the debounced read-back"
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    status = await read_register(dut, ADDR_STATUS)
    assert (status >> 3) & 1 == 1, "STATUS latch clear after the debounced OVP trip"
    await check(dut, model)

    await press_reset_button(dut, model)
    await bring_up(dut, model, pgood=False)

    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    rose = await edge_within(dut, "latch_out", rising=True, timeout_ms=SETTLE_LATCH_MS)
    assert rose is not None, "latch_out never rose under a persistent overcurrent"
    status = await read_register(dut, ADDR_STATUS)
    elapsed_ms = get_sim_time("ns") / 1_000_000 - rose
    if elapsed_ms < 0.5 * FAULT_ASSERT_MS:
        assert (status >> 3) & 1 == 0, \
            f"STATUS latch set {elapsed_ms:.3f} ms after latch_out rose, before the read-back debounced"
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await set_knob(dut, model, "overcurrent", 0)
    status = await read_register(dut, ADDR_STATUS)
    assert (status >> 3) & 1 == 1, "STATUS latch clear after the strikes latched"
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def status_switch_follows_debounced_level(dut):

    """
    Purpose: Gap group 1 (enable-switch status bit). STATUS[4] is the debounced
             switch, the level that gates the supervisor. Switch turned on: 5 ms
             later (debounce 20 ms) the bit is still clear. Running, then a drop
             of the switch for 5 ms, shorter than the debounce: the bit stays
             set and the converter keeps running. A bit fed the synchronised,
             undebounced switch gets both wrong.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, 5)
    status = await read_register(dut, ADDR_STATUS)
    assert (status >> 4) & 1 == 0, "STATUS en_switch set 5 ms after the switch closed, inside its debounce"
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)

    await FallingEdge(dut.clk)
    dut.en_from_switch.value = 0
    await wait_ms(dut, model, 5)
    status = await read_register(dut, ADDR_STATUS)
    assert (status >> 4) & 1 == 1, "STATUS en_switch dropped on a 5 ms switch drop-out, inside its debounce"
    assert status & 0x3 == S_RUN, f"STATUS state {status & 0x3} during the switch drop-out, wanted S_RUN"
    await FallingEdge(dut.clk)
    dut.en_from_switch.value = 1
    await wait_ms(dut, model, 1)
    await check(dut, model)

    await check_sva(dut, failures_before)


# Groups 1 (telemetry counters and FAULT_TIME) follow.

# ADDR_FTIME: low byte of the 3-byte fault-episode start time (0x1E-0x20)
ADDR_FTIME = 0x1E
# MOD_TOL_CLKS: clocks of slack on a duty or period reading against the modulator
MOD_TOL_CLKS = 2
# OSC_ON_ALT: a second modulator on-time, to see the measurement follow it
OSC_ON_ALT = 60


def counter_address(*names):

    """
    Purpose: The register address host_if_constants gives the first of these
             names, or None if it has none of them.
    """
    import host_if_constants
    for name in names:
        value = getattr(host_if_constants, name, None)
        if value is not None:
            return value
    return None


async def expect_modulator_counters(dut, on_clks, where):

    """
    Purpose: Read DUTY_COUNT and PREV_PERIOD and compare them with the
             modulator's own pulse width and period, as driven at the pins.
             Does nothing, with a log line, for a register whose address
             host_if_constants does not name.
    """
    from top_constants import OSC_PERIOD_CLKS
    duty_addr   = counter_address("ADDR_DUTY_COUNT", "ADDR_DUTY")
    period_addr = counter_address("ADDR_PREV_PERIOD", "ADDR_PERIOD")
    if duty_addr is None or period_addr is None:
        dut._log.warning(f"{where}: DUTY_COUNT / PREV_PERIOD address not named in host_if_constants")
        return
    duty   = await read_register(dut, duty_addr)
    period = await read_register(dut, period_addr)
    assert abs(duty - on_clks) <= MOD_TOL_CLKS, \
        f"{where}: DUTY_COUNT {duty}, the modulator pulse is {on_clks} clocks"
    assert abs(period - OSC_PERIOD_CLKS) <= MOD_TOL_CLKS, \
        f"{where}: PREV_PERIOD {period}, the modulator period is {OSC_PERIOD_CLKS} clocks"


@cocotb.test(skip=not TELEMETRY)
async def counters_readable_in_every_state(dut):

    """
    Purpose: Gap group 1 (DUTY_COUNT, PREV_PERIOD, FCOUNT_SS telemetry). The
             modulator measurements are readable and follow the modulator in
             every state, not only in S_RUN: with the host enable clear, in the
             hiccup cool-down, and with the strikes latched. In each the
             modulator's on-time is set to a new value and DUTY_COUNT and
             PREV_PERIOD are compared with it. A measurement that is cleared or
             frozen when En is low, in S_HICCUP, while latched or while the
             host has disabled, or a telemetry value shown only in S_RUN or only
             while En is high, reads zero or the old width. FCOUNT_SS, the
             frozen soft-start count, must still be non-zero in S_RUN.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await expect_modulator_counters(dut, OSC_ON_NOMINAL, "S_RUN")
    fcount_addr = counter_address("ADDR_FCOUNT_SS", "ADDR_FCOUNT")
    if fcount_addr is not None:
        assert await read_register(dut, fcount_addr) != 0, "FCOUNT_SS reads zero in S_RUN"

    # host disable: S_OFF, En low
    await host_disable(dut, model)
    await wait_ms(dut, model, 0.5)
    await check(dut, model)
    assert int(dut.En.value) == 0
    await expect_modulator_counters(dut, OSC_ON_NOMINAL, "host-disabled")
    dut.osc_on_clks.value = OSC_ON_ALT
    await ClockCycles(dut.clk, 400)
    await expect_modulator_counters(dut, OSC_ON_ALT, "host-disabled, modulator changed")
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await ClockCycles(dut.clk, 400)
    await host_enable(dut, model)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)

    # hiccup cool-down
    await trip_once(dut, model)
    await wait_ms(dut, model, 0.3)
    assert int(dut.En.value) == 0, "En high 0.3 ms after a trip, not in a cool-down"
    await expect_modulator_counters(dut, OSC_ON_NOMINAL, "S_HICCUP")
    assert int(dut.En.value) == 0, "the cool-down ended inside the counter reads"
    await wait_ms(dut, model, SETTLE_HICCUP_MS)
    await check(dut, model)

    # latched
    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await wait_ms(dut, model, SETTLE_LATCH_MS)
    await set_knob(dut, model, "overcurrent", 0)
    await check(dut, model)
    assert model.latch_out == 1
    dut.osc_on_clks.value = OSC_ON_ALT
    await ClockCycles(dut.clk, 400)
    await expect_modulator_counters(dut, OSC_ON_ALT, "latched")
    dut.osc_on_clks.value = OSC_ON_NOMINAL

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def fault_time_is_episode_start(dut):

    """
    Purpose: Gap group 1 (FTIME). The three FTIME bytes at 0x1E hold the
             timestamp at which the fault episode began. Read in the cool-down
             of a trip, the value lies between the TIME snapshots taken just
             before and just after the trip - an age (now minus start) or a
             byte-reversed value is far outside it.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    await wait_ms(dut, model, 5)

    before = await read_register(dut, ADDR_TIME, 3)
    await trip_once(dut, model)
    await wait_ms(dut, model, 0.3)
    assert int(dut.En.value) == 0, "En high 0.3 ms after a trip, not in a cool-down"
    first  = await read_register(dut, ADDR_FTIME, 3)
    after  = await read_register(dut, ADDR_TIME, 3)
    assert int(dut.En.value) == 0, "the cool-down ended inside the FTIME reads"

    assert before - 2 <= first <= after + 2, \
        f"FTIME {first:#08x} outside the trip window: TIME {before:#08x} before, {after:#08x} after"

    await wait_ms(dut, model, SETTLE_HICCUP_MS)
    await check(dut, model)
    await check_sva(dut, failures_before)


# SS_SLOW_CYCLES_PER_STEP: soft-start cycles per ramp step, long enough that the
#                          ramp (about 40 ms) outlasts the counter reads
SS_SLOW_CYCLES_PER_STEP = 255
# ADDR_FAULT_LOG_DEFAULT: the fault-cause register, 0x1D, if host_if_constants names none
ADDR_FAULT_LOG_DEFAULT = 0x1D


def fault_log_address():

    """
    Purpose: The fault-cause register address: host_if_constants' name for it,
             else 0x1D.
    """
    address = counter_address("ADDR_FAULT_CAUSE", "ADDR_FAULT_LOG", "ADDR_FAULT")
    return ADDR_FAULT_LOG_DEFAULT if address is None else address


async def read_fault_log(dut):

    """
    Purpose: One read of the fault-cause register.
    """
    return await read_register(dut, fault_log_address())


async def both_faults_at_once(dut, model, value):

    """
    Purpose: OTP and UVLO driven on the same falling edge, so both qualify in
             the same clock.
    """
    await FallingEdge(dut.clk)
    dut.OTP_trig.value  = value
    dut.UVLO_trig.value = value
    model.set_otp(value)
    model.set_uvlo(value)


@cocotb.test(skip=not TELEMETRY)
async def counters_in_off_and_soft_start(dut):

    """
    Purpose: Gap group 1 (DUTY_COUNT, PREV_PERIOD in S_OFF and S_SS and above the
             ceiling). The modulator measurement is the synchronised modulator
             pulse, whatever the state and whatever the gate does: (a) in S_OFF
             straight after reset, never enabled; (b) in S_SS, with the ramp
             slowed so it is still running, where the gate pulse is still cut
             short of the modulator's; (c) in S_RUN with a modulator pulse
             above the ceiling, where the gate is cut to MAX_ON + 1 but the
             reading must stay the modulator's. A measurement of the gate
             pulse, of the inverted modulator, or one made only in some states
             reads another width.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
    from board import bytes_le
    from top_constants import FAST_CLEAN_RUN

    model = SupervisorModel()
    failures_before = await start(dut, model)

    await wait_ms(dut, model, 1)
    assert int(dut.En.value) == 0
    await expect_modulator_counters(dut, OSC_ON_NOMINAL, "S_OFF after reset")

    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
            + bytes_le(50_000, 3) + [SS_SLOW_CYCLES_PER_STEP] + bytes_le(FAST_CLEAN_RUN, 3))
    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SWITCH_DEBOUNCE_MS + 3)
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3}, wanted S_SS in a slowed ramp"
    await expect_modulator_counters(dut, OSC_ON_NOMINAL, "S_SS")
    dut.osc_on_clks.value = OSC_ON_ALT
    await ClockCycles(dut.clk, 400)
    await expect_modulator_counters(dut, OSC_ON_ALT, "S_SS, modulator changed")
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_SS, "the ramp ended inside the counter reads"

    await host_disable(dut, model)
    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await configure_fast_timers(dut, model)
    await host_enable(dut, model)
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)
    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
    await ClockCycles(dut.clk, 400)
    width = await measure_pulse(dut, "PWM_out")
    assert width == MAX_ON_COUNTS + 1, f"PWM_out pulse {width} clocks, ceiling {MAX_ON_COUNTS} + 1"
    await expect_modulator_counters(dut, OSC_ON_ABOVE_CEILING, "S_RUN above the ceiling")
    dut.osc_on_clks.value = OSC_ON_NOMINAL

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def fault_log_otp_and_uvlo_together(dut):

    """
    Purpose: Gap group 2 (OTP and UVLO together). With OTP alone and UVLO alone
             the fault-cause register takes a different value from the settled
             baseline, and the two differ. With both faults qualifying in the
             same clock the register holds every bit either one gave: neither
             cause may outrank or mask the other. The register is compared with
             its own readings, so the test does not depend on the encoding.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    base = await read_fault_log(dut)

    await set_knob(dut, model, "OTP_trig", 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    log_otp = await read_fault_log(dut)
    await set_knob(dut, model, "OTP_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)

    await set_knob(dut, model, "UVLO_trig", 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    log_uvlo = await read_fault_log(dut)
    await set_knob(dut, model, "UVLO_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)

    assert log_otp != base, f"fault log {log_otp:#04x} unchanged by an over-temperature stop"
    assert log_uvlo != base, f"fault log {log_uvlo:#04x} unchanged by an undervoltage stop"
    assert log_otp != log_uvlo, f"fault log {log_otp:#04x} the same for OTP and UVLO"

    await both_faults_at_once(dut, model, 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    log_both = await read_fault_log(dut)
    assert log_both & log_otp == log_otp, \
        f"fault log {log_both:#04x} with OTP and UVLO together lost the OTP bits {log_otp:#04x}"
    assert log_both & log_uvlo == log_uvlo, \
        f"fault log {log_both:#04x} with OTP and UVLO together lost the UVLO bits {log_uvlo:#04x}"
    await both_faults_at_once(dut, model, 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def fault_log_survives_switch_off_and_writes(dut):

    """
    Purpose: Gap group 2 (the record must not clear). After an over-temperature
             stop the fault-cause register holds its value when the enable
             switch is then turned off and the debounce has passed, when a write
             is aimed at its address, and when a write frame is aborted. A
             record held in reset while the switch is off, or one a write clears,
             reads back changed.
    """
    from spi_driver import spi_write

    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    base = await read_fault_log(dut)

    await set_knob(dut, model, "OTP_trig", 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    log_otp = await read_fault_log(dut)
    assert log_otp != base, f"fault log {log_otp:#04x} unchanged by an over-temperature stop"

    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    log_off = await read_fault_log(dut)
    assert log_off == log_otp, f"fault log {log_off:#04x} after the switch went off, was {log_otp:#04x}"

    await spi_write(dut, fault_log_address(), [0x00])
    log_write = await read_fault_log(dut)
    assert log_write == log_otp, f"fault log {log_write:#04x} after a write to its address, was {log_otp:#04x}"

    await FallingEdge(dut.clk)
    dut.CS_n.value = 0
    await ClockCycles(dut.clk, 20)
    await FallingEdge(dut.clk)
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, 20)
    log_abort = await read_fault_log(dut)
    assert log_abort == log_otp, f"fault log {log_abort:#04x} after an aborted frame, was {log_otp:#04x}"

    await set_knob(dut, model, "OTP_trig", 0)
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def fault_log_ignores_undebounced_flags(dut):

    """
    Purpose: Gap group 2 (debounced causes only). The fault-cause register is
             fed the same debounced flags the supervisor acts on. Over-temperature
             and undervoltage pulses of 0.8 ms, shorter than the 1 ms debounce,
             leave it at its baseline. After the analog OVP trips the SCR, a
             read made at once, while En is still high and the read-back has not
             yet debounced, still shows the baseline; after the debounce it
             shows the OVP cause. A log fed the synchronised, undebounced flags
             changes on the glitch or on the early read.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    base = await read_fault_log(dut)

    for knob in ["OTP_trig", "UVLO_trig"]:
        await glitch_knob(dut, knob, 1, ms_clocks(0.8 * FAULT_ASSERT_MS))
        await wait_ms(dut, model, 0.5)
        await check(dut, model)
        after = await read_fault_log(dut)
        assert after == base, f"fault log {after:#04x} after a sub-debounce {knob} pulse, was {base:#04x}"

    await pulse_knob(dut, "ovp_trip", 10)
    model.ovp_trip()
    en_before = int(dut.En.value)
    early = await read_fault_log(dut)
    en_after = int(dut.En.value)
    assert en_before == 1, "En already low when the fault log was read after the OVP trip"
    if en_after == 1:
        assert early == base, \
            f"fault log {early:#04x} shows the OVP before its read-back debounced, was {base:#04x}"
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    late = await read_fault_log(dut)
    assert late != base, f"fault log {late:#04x} unchanged after the debounced OVP trip"

    await check_sva(dut, failures_before)


# Groups 1 and 2 of the pmic_top gap decisions (fault-log contents, free-running
# timestamp) follow.

# TICK_NS: one timestamp tick, a millisecond
TICK_NS = 1_000_000
# TICK_PHASE_STEPS: probes of the bisection that locates a tick boundary (resolution TICK_NS / 2**12)
TICK_PHASE_STEPS = 12
# TICK_DRIFT_SPAN: ticks between the two boundary measurements of the rate test
TICK_DRIFT_SPAN = 270
# TICK_PHASE_TOL_NS: how far the boundary may move between them; a tick one clock short drifts 5.4 us
TICK_PHASE_TOL_NS = 1_500
# TIME_FREE_RUN_TOL: timestamp ticks of slack on a read against the elapsed time
TIME_FREE_RUN_TOL = 2
# CS_STALL_MS: a CS_n-low stall longer than the 2 ms dead-master timeout
CS_STALL_MS = 2.5
# PARTIAL_SCK_PULSES: SCK pulses of a frame that is cut off before a byte is complete
PARTIAL_SCK_PULSES = 5
# SCK_HALF_CLKS: clocks of each half period of a hand-driven SCK
SCK_HALF_CLKS = 6


async def otp_episode(dut, model):

    """
    Purpose: One over-temperature stop and recovery, settled, with the model
             told: the fault log has a record to hold.
    """
    await set_knob(dut, model, "OTP_trig", 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await set_knob(dut, model, "OTP_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)


async def partial_frame(dut):

    """
    Purpose: A frame cut off after a few SCK pulses: CS_n low, SCK pulsed
             PARTIAL_SCK_PULSES times with MOSI low, then CS_n high before any
             byte is complete.
    """
    await FallingEdge(dut.clk)
    dut.CS_n.value = 0
    for _ in range(PARTIAL_SCK_PULSES):
        await ClockCycles(dut.clk, SCK_HALF_CLKS)
        await FallingEdge(dut.clk)
        dut.SCK.value = 1
        await ClockCycles(dut.clk, SCK_HALF_CLKS)
        await FallingEdge(dut.clk)
        dut.SCK.value = 0
    await ClockCycles(dut.clk, SCK_HALF_CLKS)
    await FallingEdge(dut.clk)
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, 20)


async def stalled_frame(dut):

    """
    Purpose: A master that selects the slave and goes silent past the dead-master
             timeout, then lets go: the slave times the frame out.
    """
    await FallingEdge(dut.clk)
    dut.CS_n.value = 0
    await Timer(int(CS_STALL_MS * 1_000_000), units="ns")
    await FallingEdge(dut.clk)
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, 20)


async def wrong_key_write(dut):

    """
    Purpose: A threshold write whose key is wrong, carrying the reset values,
             so it changes nothing even if it were accepted: a frame that ends
             without being validated.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY

    wrong_key = WRITE_KEY ^ 0xFF
    await spi_write(dut, ADDR_WRITE_KEY,
                    [wrong_key, TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS])
    await ClockCycles(dut.clk, 20)


async def write_to_fault_log(dut):

    """
    Purpose: Writes aimed at the fault-cause register, which is read-only: all
             ones and a single one, the values a write-1-to-clear register takes.
    """
    from spi_driver import spi_write

    await spi_write(dut, fault_log_address(), [0xFF])
    await spi_write(dut, fault_log_address(), [0x01])


async def switch_press(dut, model):

    """
    Purpose: The enable switch off past its debounce and on again past it, the
             converter back in S_RUN: a fresh press.
    """
    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)


@cocotb.test(skip=not TELEMETRY)
async def fault_log_ignores_sub_window_overcurrent(dut):

    """
    Purpose: AI-written, gap group 1 (single CP excursion). The fault log records
             an overcurrent only when fault_arbiter's run window trips, not
             whenever the valley comparator is seen high. A 10-clock excursion
             and then 11 faulted cycles of every 16 for 2 ms - one short of
             the 12-of-16 trip, no strike taken - must leave the log as it was
             read just before. A log fed the live comparator shows the
             overcurrent cause.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    base = await read_fault_log(dut)

    await pulse_knob(dut, "overcurrent", 10)
    await wait_ms(dut, model, 0.5)
    dut.oc_per16.value = TRIP_RUN_DEFAULT - 1
    await wait_ms(dut, model, 2)
    dut.oc_per16.value = 0
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 0

    after = await read_fault_log(dut)
    assert after == base, \
        f"fault log {after:#04x} after overcurrent excursions that never tripped the window, was {base:#04x}"

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def fault_log_soft_start_overcurrent(dut):

    """
    Purpose: AI-written, gap group 1 (hiccup out of S_SS). An overcurrent that
             trips the soft-start window, with TRIP_RUN raised to 16 so the run
             window cannot, sends the converter to a hiccup and must be
             logged: the fault log read afterwards is not zero and not what it
             was read as just before the restart. A log whose soft-start cause
             is fed from the run window never records it.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await write_live_thresholds(dut, trip_run=WINDOW_RUN)
    await host_disable(dut, model)
    await wait_ms(dut, model, 0.1)
    base = await read_fault_log(dut)

    dut.oc_per16.value = TRIP_SS_DEFAULT // 2
    await host_enable(dut, model)
    model.overcurrent_trip()
    await ClockCycles(dut.clk, ms_clocks(0.12))           # 54 of the ~71 ramp cycles
    dut.oc_per16.value = 0
    await settle(dut, model, 0.5)
    await check(dut, model)

    log_ss = await read_fault_log(dut)
    assert log_ss != 0, "fault log empty after a soft-start overcurrent hiccup"
    assert log_ss != base, f"fault log {log_ss:#04x} unchanged by a soft-start overcurrent hiccup"

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def fault_log_survives_disturbances(dut):

    """
    Purpose: AI-written, gap group 1 (the record must not clear). One reference
             over-temperature episode is read to learn what its record looks
             like. Then, for each of: a fresh switch press, a write to the
             fault-cause register, a write with the wrong key, a frame cut off
             after a few SCK pulses, and a frame stalled past the dead-master
             timeout, the same episode is made again, the disturbance follows,
             and the register read back must equal the reference. A record
             that a switch press, a write to 0x1D or any transaction that
             ended unvalidated also wipes reads back empty or changed.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    base = await read_fault_log(dut)

    await otp_episode(dut, model)
    reference = await read_fault_log(dut)
    assert reference != base, f"fault log {reference:#04x} unchanged by an over-temperature stop"

    disturbances = [
        ("switch press",          lambda: switch_press(dut, model)),
        ("write to the fault log", lambda: write_to_fault_log(dut)),
        ("wrong-key write",       lambda: wrong_key_write(dut)),
        ("partial frame",         lambda: partial_frame(dut)),
        ("stalled frame",         lambda: stalled_frame(dut)),
    ]
    for name, disturb in disturbances:
        dut._log.info(f"disturbance: {name}")
        await otp_episode(dut, model)
        await disturb()
        held = await read_fault_log(dut)
        assert held == reference, f"fault log {held:#04x} after a {name}, the record was {reference:#04x}"

    await check(dut, model)
    await check_sva(dut, failures_before)


async def expect_free_running(dut, previous, why):

    """
    Purpose: Read the timestamp and require that it has advanced by exactly the
             simulation time since the previous read (one tick a millisecond),
             whatever happened in between. Returns the read, for the next
             comparison.
    """
    current  = await read_timestamp(dut, False)
    expected = previous[1] + (current[0] - previous[0]) / TICK_NS
    assert abs(current[1] - expected) <= TIME_FREE_RUN_TOL, \
        f"{why}: timestamp {current[1]}, free-running it would be {expected:.1f} (was {previous[1]})"
    return current


@cocotb.test(skip=not TELEMETRY)
async def timestamp_free_runs_through_events(dut):

    """
    Purpose: AI-written, gap group 2 (free-running timestamp). The timestamp
             counts from reset and is never restarted. With about 30 ms on the
             clock, each of these is followed by a TIME read that must lie on
             the straight line from the read before: the host reading the
             fault log and the fault-time bytes, with and without a record; a
             hiccup cool-down; a fresh switch press; the strikes latching. A
             timestamp restarted by any of them, or held in reset while the
             latch is set, falls far below the line.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    await wait_ms(dut, model, 10)
    stamp = await read_timestamp(dut, False)
    assert stamp[1] >= 20, f"timestamp {stamp[1]} ticks after more than 30 ms of run"

    await read_fault_log(dut)
    await read_register(dut, ADDR_FTIME, 3)
    stamp = await expect_free_running(dut, stamp, "after reading the fault log with no record")

    await otp_episode(dut, model)
    await read_fault_log(dut)
    await read_register(dut, ADDR_FTIME, 3)
    stamp = await expect_free_running(dut, stamp, "after reading a fault record")

    await trip_once(dut, model)
    await wait_ms(dut, model, SETTLE_HICCUP_MS)
    await check(dut, model)
    stamp = await expect_free_running(dut, stamp, "after a hiccup cool-down")

    await switch_press(dut, model)
    stamp = await expect_free_running(dut, stamp, "after a fresh switch press")

    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await wait_ms(dut, model, SETTLE_LATCH_MS)
    await set_knob(dut, model, "overcurrent", 0)
    await check(dut, model)
    assert model.latch_out == 1
    stamp = await expect_free_running(dut, stamp, "with the strike latch set")
    await wait_ms(dut, model, 5)
    stamp = await expect_free_running(dut, stamp, "5 ms into the latched state")

    await check_sva(dut, failures_before)


async def read_time_at(dut, target_ns):

    """
    Purpose: Wait until the simulation time target_ns and start a TIME read there.
    """
    now = int(get_sim_time("ns"))
    assert target_ns >= now, f"timestamp probe due at {target_ns} ns, simulation already at {now} ns"
    if target_ns > now:
        await Timer(target_ns - now, units="ns")
    return await read_register(dut, ADDR_TIME, 3)


async def measure_tick_phase(dut, origin_ns):

    """
    Purpose: Where, within a tick, a TIME read started at that offset sees the
             next tick: a bisection over TICK_PHASE_STEPS reads, one in each
             successive tick, at origin_ns + k ticks + a trial offset. The read
             at the origin itself fixes the count the later reads are
             compared with. Returns the offset in ns (resolution a few hundred
             ns); it moves only if the tick is not exactly the tick length.
    """
    base = await read_time_at(dut, origin_ns)
    lo, hi = 0, TICK_NS
    for k in range(1, TICK_PHASE_STEPS + 1):
        mid   = (lo + hi) // 2
        value = await read_time_at(dut, origin_ns + k * TICK_NS + mid)
        advanced = value - base - k
        assert advanced in (0, 1), \
            f"timestamp {value} at probe {k}, {base} at the origin: not one tick per millisecond"
        if advanced:
            hi = mid
        else:
            lo = mid
    return hi


@cocotb.test(skip=not TELEMETRY)
async def timestamp_tick_length_exact(dut):

    """
    Purpose: AI-written, gap group 2 (the timestamp rate). The tick is exactly
             one millisecond of clocks. The position of a tick boundary,
             relative to a read's start time, is found by bisection twice, 270
             ticks apart; it must not have moved by more than 1.5 us. A
             prescaler one clock short of the right count makes each tick one
             clock (20 ns) short, so the boundary slips 5.4 us over the span,
             far more than the bisection's resolution and the read's
             clock alignment.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)

    origin = int(get_sim_time("ns")) + TICK_NS
    phase_first = await measure_tick_phase(dut, origin)
    phase_later = await measure_tick_phase(dut, origin + TICK_DRIFT_SPAN * TICK_NS)
    dut._log.info(f"tick boundary at offset {phase_first} ns, then {phase_later} ns")
    assert abs(phase_later - phase_first) <= TICK_PHASE_TOL_NS, \
        f"tick boundary moved {phase_later - phase_first} ns in {TICK_DRIFT_SPAN} ticks: the tick is not exactly 1 ms"

    await check_sva(dut, failures_before)


# ==============================================================================
# Batch A - gap group 1 of the pmic_top gap decisions: "telemetry counters read
# only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD,
# FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host
# disable, and duty and period are not compared with the modulator's own pulse
# widths".
#
# AI-written, below the same header as the tests above; everything above the
# header is the designer's. These tests read DUTY_COUNT and PREV_PERIOD in
# S_OFF (never enabled, host-disabled, latched), in S_SS, in S_HICCUP and in
# S_RUN above the ceiling, each time after moving the modulator's on-time, and
# compare them exactly with the modulator's own pulse width and period as the
# harness drives them. FCOUNT_SS is read in S_RUN after a soft start that saw
# faulted cycles. The register addresses are fixed below: host_if_constants
# has no names for them, so a lookup by name would skip the checks.
# ==============================================================================

# _A_ON_OFF: modulator on-time while the converter is off - not the nominal 50,
#            so a measurement frozen at the last S_RUN width reads wrong, and
#            not half the period, so the inverted pulse (74 clocks) differs too
_A_ON_OFF = 37
# _A_ON_ALT: a second on-time, above the early soft-start ceiling, so a gate
#            pulse cut by the ramp is shorter than the modulator's
_A_ON_ALT = 66
# _A_SLOW_CYCLES_PER_STEP: ramp cycles per step for a soft start of about 40 ms,
#                          long enough to read the counters inside S_SS
_A_SLOW_CYCLES_PER_STEP = 255
# _A_LONG_HICCUP_BASE: a 5 ms hiccup base in clocks, so the first cool-down
#                      (10 ms) outlasts the counter reads made inside it
_A_LONG_HICCUP_BASE = 250_000
# _A_SETTLE_CLKS: clocks for the measurement to follow a new on-time - three
#                 modulator periods
_A_SETTLE_CLKS = 3 * 111
# _A_SS_FAULTS_PER16: faulted cycles of every 16 during the soft start - 26 of
#                     32, under the 28-of-32 soft-start trip
_A_SS_FAULTS_PER16 = TRIP_SS_DEFAULT // 2 - 1


# _A_ADDR_DUTY_COUNT, _A_ADDR_PREV_PERIOD, _A_ADDR_FCOUNT_SS: the telemetry
#   registers. host_if_constants names none of them, so they were located by
#   reading the register map over SPI while moving the modulator's on-time and
#   faulting the soft start (0x13 follows the on-time, 0x14 the period, 0x16
#   the soft-start fault count). Between STRIKE_LEVEL (0x12) and TIME (0x18).
_A_ADDR_DUTY_COUNT, _A_ADDR_PREV_PERIOD, _A_ADDR_FCOUNT_SS = 0x13, 0x14, 0x16
# _A_COUNT_OFFSET: DUTY_COUNT and PREV_PERIOD hold the last index of their
#                  count, one below the clocks counted: a 50-clock pulse reads
#                  49 and the 111-clock period 110. The same offset in both.
_A_COUNT_OFFSET = 1


async def _a_write_timer_bank(dut, model, hiccup_base_clks, cycles_per_step):

    """
    Purpose: One keyed frame writing the whole bank as configure_fast_timers
             does, but with the given hiccup base and ramp cycles per step (both
             S_OFF-only, so written before the switch is turned on). The model
             takes the same timers.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
    from board import bytes_le
    from top_constants import FAST_CLEAN_RUN

    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
            + bytes_le(hiccup_base_clks, 3) + [cycles_per_step] + bytes_le(FAST_CLEAN_RUN, 3))
    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
    model.fast_timers()
    model.hiccup_base_ms  = hiccup_base_clks * CLK_PERIOD_NS / 1_000_000
    model.cycles_per_step = cycles_per_step


async def _a_set_modulator(dut, on_clks):

    """
    Purpose: Move the modulator's on-time just after one of its rising edges,
             so the change adds no edge of its own, and let three periods pass
             for the measurement to follow.
    """
    await RisingEdge(dut.Osc_in)
    await FallingEdge(dut.clk)
    dut.osc_on_clks.value = on_clks
    await ClockCycles(dut.clk, _A_SETTLE_CLKS)


async def _a_expect_duty_and_period(dut, on_clks, where):

    """
    Purpose: Read DUTY_COUNT and PREV_PERIOD and compare them exactly with the
             modulator's own on-time and period, as the harness drives them.
    """
    from top_constants import OSC_PERIOD_CLKS
    duty   = await read_register(dut, _A_ADDR_DUTY_COUNT)
    period = await read_register(dut, _A_ADDR_PREV_PERIOD)
    dut._log.info(f"{where}: DUTY_COUNT {duty}, PREV_PERIOD {period}, modulator {on_clks}/{OSC_PERIOD_CLKS}")
    assert duty == on_clks - _A_COUNT_OFFSET, \
        f"{where}: DUTY_COUNT {duty}, the modulator's on-time is {on_clks} clocks (reads {on_clks - _A_COUNT_OFFSET})"
    assert period == OSC_PERIOD_CLKS - _A_COUNT_OFFSET, \
        f"{where}: PREV_PERIOD {period}, the modulator's period is {OSC_PERIOD_CLKS} clocks (reads {OSC_PERIOD_CLKS - _A_COUNT_OFFSET})"


@cocotb.test(skip=not TELEMETRY)
async def a_telemetry_counters_off_and_soft_start(dut):

    """
    Purpose: Gap group 1 (DUTY_COUNT and PREV_PERIOD in S_OFF and S_SS). Straight
             after reset, the converter never enabled (S_OFF, En low, PWM_out
             low), the modulator's on-time is moved to 37 clocks: DUTY_COUNT
             must show 37 clocks and PREV_PERIOD 111 (each read one below, see
             _A_COUNT_OFFSET). Then a 40 ms soft start: in S_SS, with the gate
             pulse still cut by the ramp, the on-time is moved to 66 and the
             counters must show 66 and 111. A pwm_stats held in reset
             or not fed while En is low or outside S_SS/S_RUN, one fed PWM_out
             or the inverted modulator, a DUTY_COUNT shown only while En is high
             and a PREV_PERIOD shown only in S_RUN all read another value.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)

    await wait_ms(dut, model, 0.5)
    await _a_set_modulator(dut, _A_ON_OFF)
    assert int(dut.En.value) == 0 and int(dut.PWM_out.value) == 0, "converter not off after reset"
    await _a_expect_duty_and_period(dut, _A_ON_OFF, "S_OFF after reset")
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_OFF, f"STATUS state {status & 0x3} after reset, wanted S_OFF"

    await _a_write_timer_bank(dut, model, 50_000, _A_SLOW_CYCLES_PER_STEP)
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SWITCH_DEBOUNCE_MS + 3)
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3}, wanted S_SS in a slowed ramp"
    await _a_set_modulator(dut, _A_ON_ALT)
    gate = await measure_pulse(dut, "PWM_out")
    assert gate < _A_ON_ALT, f"gate pulse {gate} clocks in S_SS, not cut short of the modulator's {_A_ON_ALT}"
    await _a_expect_duty_and_period(dut, _A_ON_ALT, "S_SS")
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_SS, "the ramp ended inside the counter reads"

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def a_telemetry_counters_in_hiccup(dut):

    """
    Purpose: Gap group 1 (DUTY_COUNT and PREV_PERIOD in S_HICCUP). With a 5 ms
             hiccup base, one overcurrent trip gives a 10 ms cool-down. Inside
             it (STATUS shows S_HICCUP, En low) the modulator's on-time is moved
             to 37 clocks and the counters must show 37 and 111. A pwm_stats
             held in reset through the cool-down or while En is low, or not fed
             outside S_SS/S_RUN, reads 0 or the old 50. The converter then
             retries to S_RUN as the model expects.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)

    await _a_write_timer_bank(dut, model, _A_LONG_HICCUP_BASE, 1)
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)
    await _a_expect_duty_and_period(dut, OSC_ON_NOMINAL, "S_RUN")

    cool_down = await trip_once(dut, model)
    assert cool_down >= 9, f"the model expects a {cool_down} ms cool-down, wanted 10"
    await wait_ms(dut, model, 0.3)
    assert int(dut.En.value) == 0, "En high 0.3 ms after a trip, not in a cool-down"
    await _a_set_modulator(dut, _A_ON_OFF)
    await _a_expect_duty_and_period(dut, _A_ON_OFF, "S_HICCUP")
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == 3, f"STATUS state {status & 0x3} after the counter reads, wanted S_HICCUP"
    assert int(dut.En.value) == 0, "the cool-down ended inside the counter reads"

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await settle(dut, model, cool_down + 1)
    await check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def a_telemetry_counters_disabled_latched_capped(dut):

    """
    Purpose: Gap group 1 (DUTY_COUNT and PREV_PERIOD after a host disable, above
             the ceiling and after a latch). (a) Keyed host disable: S_OFF, the
             on-time moved to 37 - the counters show 37 and 111. (b) Back in
             S_RUN, a 100-clock modulator pulse that pwm_mask cuts to 84: the
             counters read the modulator's 100, not the gate's. (c) A persistent
             overcurrent latches the strikes; latched, the on-time moved to 66 -
             the counters show 66 and 111. A pwm_stats cleared while the host
             enable is clear or while the latch is set, or fed PWM_out, reads
             another value.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await host_disable(dut, model)
    await wait_ms(dut, model, 0.5)
    await check(dut, model)
    await _a_set_modulator(dut, _A_ON_OFF)
    assert int(dut.En.value) == 0, "En high with the host enable clear"
    await _a_expect_duty_and_period(dut, _A_ON_OFF, "host-disabled")

    await _a_set_modulator(dut, OSC_ON_NOMINAL)
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    await _a_set_modulator(dut, OSC_ON_ABOVE_CEILING)
    gate = await measure_pulse(dut, "PWM_out")
    assert gate == MAX_ON_COUNTS + 1, f"PWM_out pulse {gate} clocks, ceiling {MAX_ON_COUNTS} + 1"
    await _a_expect_duty_and_period(dut, OSC_ON_ABOVE_CEILING, "S_RUN above the ceiling")
    await _a_set_modulator(dut, OSC_ON_NOMINAL)

    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await wait_ms(dut, model, SETTLE_LATCH_MS)
    await set_knob(dut, model, "overcurrent", 0)
    await check(dut, model)
    assert model.latch_out == 1 and int(dut.latch_out.value) == 1, "the strikes did not latch"
    await _a_set_modulator(dut, _A_ON_ALT)
    await _a_expect_duty_and_period(dut, _A_ON_ALT, "latched")

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def a_telemetry_fcount_ss_held_in_run(dut):

    """
    Purpose: Gap group 1 (FCOUNT_SS through S_RUN). TRIP_RUN is raised to 16, so
             the run window cannot trip, and 13 of every 16 cycles are faulted
             through the soft start (26 of 32, under the 28-of-32 trip): the
             converter ramps through to S_RUN with no strike, and the soft-start
             window has counted faults. Every 32-cycle window of the pattern
             holds exactly 26 faulted cycles, so in S_RUN, after the faults are
             removed, FCOUNT_SS must read 26, and 26 again 5 ms later: the
             soft-start count is frozen and readable through S_RUN. A FCOUNT_SS
             shown only in S_SS reads 0 there.
    """
    from top_constants import WINDOW_SS

    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)
    await write_live_thresholds(dut, trip_run=WINDOW_RUN)

    dut.oc_per16.value = _A_SS_FAULTS_PER16
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    dut.oc_per16.value = 0
    await wait_ms(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 0

    first = await read_register(dut, _A_ADDR_FCOUNT_SS)
    await wait_ms(dut, model, 5)
    second = await read_register(dut, _A_ADDR_FCOUNT_SS)
    dut._log.info(f"FCOUNT_SS in S_RUN: {first}, then {second}")
    assert first == 2 * _A_SS_FAULTS_PER16, \
        f"FCOUNT_SS {first} in S_RUN, the soft start ended with {2 * _A_SS_FAULTS_PER16} of its {WINDOW_SS} cycles faulted"
    assert second == first, f"FCOUNT_SS moved from {first} to {second} in S_RUN, where it is frozen"
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_RUN, f"STATUS state {status & 0x3} at the FCOUNT_SS reads, wanted S_RUN"

    await check_sva(dut, failures_before)


# ==============================================================================
# Group 1 of the pmic_top gap decisions follows (batch B): strike accounting -
# in the designer's words, "the clean-run clear to the cycle, strikes kept
# across a switch off, host disable or switch press, a window trip lasting
# several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during
# the clean run, the clean-run cycle edge, and latch_out timing to the clock".
# Timed at the pins: the clean-run clear is seen as Red_LED1 leaving its blink
# (on-phase) for off, counted in modulator cycles; latch_out against En.
# ==============================================================================

from top_constants import FAST_CLEAN_RUN, FAST_CYCLES_PER_STEP, OSC_PERIOD_CLKS

# _B_RAMP_CYCLES: soft-start cycles from En rising to S_RUN with the fast timers -
#                 one step per cycle from the floor to the ceiling
_B_RAMP_CYCLES = (MAX_ON_COUNTS - MIN_ON_COUNTS) * FAST_CYCLES_PER_STEP
# _B_CLEAR_LAG_CLKS: clocks from the modulator's falling edge (Osc_in, the pin) that
#                    completes the clean run to Red_LED1 going off - the input
#                    synchroniser, the cycle-end edge detect, the clear and the
#                    LED register (measured on the unmodified design)
_B_CLEAR_LAG_CLKS = 5
# _B_LATCH_LAG_CLKS: clocks from En falling on the latching hiccup entry to
#                    latch_out rising - strike_counter's latch_assert, unretimed
_B_LATCH_LAG_CLKS = 1
# _B_TRIP_PHASE_CLKS: clocks after a modulator rising edge at which an overcurrent
#                     is raised, so its trip latency is the same every time
_B_TRIP_PHASE_CLKS = 2
# _B_SCR_DELTAS: where the hiccup entry lands against the SCR read-back's stop, in
#                clocks (negative: the trip first). -20000 is deep inside the
#                read-back's 1 ms debounce; 0 is the read-back rising at the
#                hiccup entry; +1 is a trip one clock after the stop
_B_SCR_DELTAS = [-20_000, -1, 0, 1]
# _B_BLINK_ON_MS: Red_LED1's blink is in its on-phase from 125 to 250 ms after a
#                 reset; the clean-run clears below are placed inside it
_B_BLINK_ON_MS = (125, 250)


def _b_now():

    """
    Purpose: The current clock index: simulation time in whole clock periods.
    """
    return int(get_sim_time("ns")) // CLK_PERIOD_NS


async def _b_wait_until(dut, index):

    """
    Purpose: Wait for the falling edge that opens clock index `index`, so a
             knob written next is sampled on that clock's rising edge.
    """
    await FallingEdge(dut.clk)
    now = _b_now()
    assert index > now, f"schedule in the past: clock {index}, now {now}"
    await ClockCycles(dut.clk, index - now)
    await FallingEdge(dut.clk)


async def _b_wait_until_ms(dut, model, at_ms):

    """
    Purpose: Let the board run steady until simulation time at_ms.
    """
    await wait_ms(dut, model, max(0.0, at_ms - model.clock()))


async def _b_tally_osc_falls(dut, tally):

    """
    Purpose: Count the modulator's falling edges (Osc_in, the pin) - the
             switching cycles - and remember the clock of the latest one.
    """
    while True:
        await FallingEdge(dut.Osc_in)
        tally["falls"] += 1
        tally["last_fall"] = _b_now()


async def _b_tally_en_rises(dut, tally):

    """
    Purpose: Remember the cycle count at each rise of En - a soft start
             beginning.
    """
    while True:
        await RisingEdge(dut.En)
        tally["en_rise"] = tally["falls"]


async def _b_record_edges(dut, name, edges):

    """
    Purpose: Record the clock index and new level of every edge of a pin.
    """
    signal = getattr(dut, name)
    level = int(signal.value)
    while True:
        await (FallingEdge(signal) if level else RisingEdge(signal))
        level = 1 - level
        edges.append((level, _b_now()))


async def _b_expect_strikes(dut, wanted, why):

    """
    Purpose: Read STRIKE_LEVEL and compare it with the strike count wanted.
    """
    strikes = await read_register(dut, ADDR_STRIKE_LEVEL)
    assert strikes == wanted, f"{why}: STRIKE_LEVEL {strikes}, wanted {wanted}"


@cocotb.test(skip=not TELEMETRY)
async def b_latch_out_rises_one_clock_after_latching_entry(dut):

    """
    Purpose: Gap group 1 (batch B): latch_out timing to the clock. A
             persistent overcurrent from S_RUN: three hiccup entries (En
             falling), the third reaching MAX_STRIKES. latch_out is driven
             straight from strike_counter's latch_assert, so it rises
             exactly _B_LATCH_LAG_CLKS clock after En falls on that third
             entry - never before it, and not a clock later as an extra
             output flop would make it - and the board's SCR follows on the
             next edge. Then the settled state is checked against the model.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    en_edges, latch_edges, scr_edges = [], [], []
    monitors = [cocotb.start_soon(_b_record_edges(dut, "En", en_edges)),
                cocotb.start_soon(_b_record_edges(dut, "latch_out", latch_edges)),
                cocotb.start_soon(_b_record_edges(dut, "latch_stat", scr_edges))]
    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await wait_ms(dut, model, SETTLE_LATCH_MS)
    for monitor in monitors:
        monitor.kill()
    await set_knob(dut, model, "overcurrent", 0)

    entries = [clock for level, clock in en_edges if level == 0]
    rises = [clock for level, clock in latch_edges if level == 1]
    scr_rises = [clock for level, clock in scr_edges if level == 1]
    assert len(entries) == MAX_STRIKES, f"{len(entries)} En falls, wanted {MAX_STRIKES} hiccup entries"
    assert len(rises) == 1, f"latch_out rose {len(rises)} times, wanted once"
    assert rises[0] - entries[-1] == _B_LATCH_LAG_CLKS, \
        f"latch_out rose {rises[0] - entries[-1]} clocks after the latching entry, wanted {_B_LATCH_LAG_CLKS}"
    assert scr_rises == [rises[0] + 1], f"SCR set at {scr_rises}, wanted one clock after latch_out ({rises[0] + 1})"

    await check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def b_strike_counted_when_scr_readback_rises_at_hiccup_entry(dut):

    """
    Purpose: Gap group 1 (batch B): a hiccup entry always costs a strike, also
             when the SCR read-back rises at that moment. The OVP trips the
             SCR; its debounced read-back stops the converter D clocks later.
             An overcurrent, raised at a fixed modulator phase so its trip
             latency L is known, is timed so the hiccup entry lands 20000
             clocks before that stop (inside the read-back's debounce), one
             clock before it, on the same clock (the read-back rising at the
             hiccup entry) and one clock after it. L and D are measured first
             on this build. Every hiccup entry (delta <= 0) must leave
             STRIKE_LEVEL at 1; a trip after the stop finds the converter off
             and takes none. A strike_counter that skips the strike while the
             SCR reads latched leaves 0.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await RisingEdge(dut.Osc_in)
    trip_at = _b_now() + 3 * OSC_PERIOD_CLKS + _B_TRIP_PHASE_CLKS
    await _b_wait_until(dut, trip_at)
    dut.overcurrent.value = 1
    model.overcurrent_trip()
    await FallingEdge(dut.En)
    latency = _b_now() - trip_at
    await ClockCycles(dut.clk, 5_000)
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    await settle(dut, model, 0.5)
    await check(dut, model)

    await FallingEdge(dut.clk)
    scr_at = _b_now()
    dut.ovp_trip.value = 1
    model.ovp_trip()
    await FallingEdge(dut.clk)
    dut.ovp_trip.value = 0
    await FallingEdge(dut.En)
    stop_delay = _b_now() - scr_at
    dut._log.info(f"trip latency {latency} clocks, SCR to stop {stop_delay} clocks")
    assert ms_clocks(FAULT_ASSERT_MS) <= stop_delay <= ms_clocks(FAULT_ASSERT_MS) + 10, \
        f"SCR read-back stopped the converter {stop_delay} clocks after the SCR set"
    await wait_ms(dut, model, 0.5)
    await check(dut, model)

    for delta in _B_SCR_DELTAS:
        await press_reset_button(dut, model)
        await bring_up(dut, model, pgood=False)
        await RisingEdge(dut.Osc_in)
        periods = (stop_delay - latency + 200) // OSC_PERIOD_CLKS + 1
        trip_at = _b_now() + periods * OSC_PERIOD_CLKS + _B_TRIP_PHASE_CLKS
        scr_at = trip_at + latency - stop_delay - delta
        await _b_wait_until(dut, scr_at)
        dut.ovp_trip.value = 1
        await FallingEdge(dut.clk)
        dut.ovp_trip.value = 0
        await _b_wait_until(dut, trip_at)
        dut.overcurrent.value = 1
        await FallingEdge(dut.En)
        stopped = _b_now() - (scr_at + stop_delay)
        await ClockCycles(dut.clk, 5_000)
        await FallingEdge(dut.clk)
        dut.overcurrent.value = 0
        assert stopped == min(delta, 0), \
            f"delta {delta}: En fell {stopped} clocks from the read-back's stop, wanted {min(delta, 0)}"
        if delta <= 0:
            model.overcurrent_trip()
        model.ovp_trip()
        await wait_ms(dut, model, SETTLE_FAULT_MS)
        await check(dut, model)
        await _b_expect_strikes(dut, 1 if delta <= 0 else 0,
                                f"hiccup entry {delta} clocks from the SCR read-back's stop")

    await press_reset_button(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def b_strike_clean_run_clear_exact_across_stops(dut):

    """
    Purpose: Gap group 1 (batch B): the clean-run clear to the cycle, strikes
             kept across stops, and what does not break the streak. One trip
             (strike 1), then a host disable / enable and a switch press (off
             past its debounce, on again): the strike must survive each, and
             the clean-run window restarts at each S_RUN entry. During the
             last run the rail leaves its window for 1 ms (PGOOD dip), the
             valley comparator fires on 11 of every 16 cycles (below the run
             window's 12) and then, with TRIP_RUN raised to 16, on 15 of 16 -
             a pattern that fills the soft-start window (30 of 32) but not
             the run window. None of these is a RUN window trip, so none
             breaks the streak. The clear is seen as Red_LED1 leaving its
             blink, placed in the blink's on-phase: it must come on the
             modulator falling edge that ends the ramp's 71 cycles plus the
             configured 45000 clean cycles after the last En rise, exactly
             _B_CLEAR_LAG_CLKS clocks after it. A target off by one, a
             cycle boundary taken from the raw Osc_in pin, the gate PWM_out
             or the inverted PWM, and a streak broken by the rail, by a
             soft-start window trip or by any comparator assertion all move
             or lose that edge; the STRIKE_LEVEL reads catch a strike taken
             twice per hiccup.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    t0 = model.clock()

    await bring_up(dut, model, pgood=False)
    await _b_wait_until_ms(dut, model, t0 + 26)
    await trip_once(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    await _b_expect_strikes(dut, 1, "one trip, after its cool-down and retry")

    await host_disable(dut, model)
    await wait_ms(dut, model, 0.5)
    await check(dut, model)
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    await _b_expect_strikes(dut, 1, "after a host disable and enable")

    await _b_wait_until_ms(dut, model, t0 + 33)
    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    await _b_expect_strikes(dut, 1, "switched off")

    tally = {"falls": 0, "last_fall": 0, "en_rise": None}
    monitors = [cocotb.start_soon(_b_tally_osc_falls(dut, tally)),
                cocotb.start_soon(_b_tally_en_rises(dut, tally))]
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)
    await _b_expect_strikes(dut, 1, "after a switch press")
    assert tally["en_rise"] is not None, "En did not rise after the switch press"

    await _b_wait_until_ms(dut, model, t0 + 85)
    await set_knob(dut, model, "PGOOD_comp", 0)
    await wait_ms(dut, model, 1)
    await set_knob(dut, model, "PGOOD_comp", 1)
    await wait_ms(dut, model, 0.2)
    await check(dut, model)

    await _b_wait_until_ms(dut, model, t0 + 95)
    dut.oc_per16.value = TRIP_RUN_DEFAULT - 1
    await wait_ms(dut, model, 2)
    dut.oc_per16.value = 0
    await wait_ms(dut, model, 0.2)
    await check(dut, model)

    await _b_wait_until_ms(dut, model, t0 + 100)
    await write_live_thresholds(dut, trip_run=WINDOW_RUN)
    dut.oc_per16.value = WINDOW_RUN - 1
    await wait_ms(dut, model, 2)
    dut.oc_per16.value = 0
    await wait_ms(dut, model, 0.2)
    await write_live_thresholds(dut)
    await check(dut, model)
    await _b_expect_strikes(dut, 1, "after the PGOOD dip and the sub-trip faults")

    cycles = _B_RAMP_CYCLES + FAST_CLEAN_RUN
    clear_at = model.clock() + (tally["en_rise"] + cycles - tally["falls"]) * CYCLE_MS
    assert t0 + _B_BLINK_ON_MS[0] + 2 < clear_at < t0 + _B_BLINK_ON_MS[1], \
        f"expected clear at {clear_at - t0:.2f} ms after reset, outside the blink's on-phase"
    await _b_wait_until_ms(dut, model, clear_at - 1)
    assert int(dut.Red_LED1.value) == 1, "Red_LED1 not in its blink on-phase 1 ms before the clear"

    cleared = await edge_within(dut, "Red_LED1", rising=False, timeout_ms=3)
    for monitor in monitors:
        monitor.kill()
    assert cleared is not None, \
        f"strikes not cleared within 2 ms of {cycles} cycles after the last En rise"
    counted = tally["falls"] - tally["en_rise"]
    lag = _b_now() - tally["last_fall"]
    assert counted == cycles, \
        f"strikes cleared on cycle {counted} after the last En rise, wanted {cycles} ({_B_RAMP_CYCLES} ramp + {FAST_CLEAN_RUN})"
    assert lag == _B_CLEAR_LAG_CLKS, \
        f"strikes cleared {lag} clocks after a modulator falling edge, wanted {_B_CLEAR_LAG_CLKS}"

    await wait_ms(dut, model, 1)
    await check(dut, model)
    await _b_expect_strikes(dut, 0, "after the clean run")
    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# Batch C: groups 1 and 2 of the pmic_top gap decisions (STATUS / FAULT_FLAGS
# against their sources; the multi-byte read snapshot) follow.
#
# Group 1, in the designer's words: "multi-byte read snapshot untested: no burst
#          read checks that every byte, at addresses outside the TIME bank too,
#          comes from the snapshot taken at the first data byte, with the source
#          changing during the read"
# Group 2, in the designer's words: "STATUS and FAULT_FLAGS bits are not
#          compared with their sources over SPI: no read during a debounce
#          window, in S_HICCUP, after a host disable, with the switch on but En
#          low, with CP high while stopped, or with OTP and UVLO together"
#
# The tests drive the testbench top's ports only and use the suite's helpers
# and the model. Several need a read whose first data byte lands on a known
# clock. An over-temperature stop lands a fixed number of clocks after OTP_trig
# rises (the debounce), and the timestamp ticks at a fixed clock of each
# millisecond, while the SPI driver's frames are clock-exact; bisection over
# the read's start finds the two adjacent offsets at which its first data byte
# falls just before and just on the change.
# ------------------------------------------------------------------------------

# _C_ADDR_FAULT_FLAGS: reg_file FAULT_FLAGS, the byte after STATUS
_C_ADDR_FAULT_FLAGS = ADDR_STATUS + 1
# _C_FF_UVLO, _C_FF_OTP, _C_FF_CP: FAULT_FLAGS bits - debounced UVLO, debounced
#                                  OTP, synchronised valley comparator (live)
_C_FF_UVLO, _C_FF_OTP, _C_FF_CP = 0x01, 0x02, 0x04
# _C_ST_PGOOD: STATUS power-good bit
_C_ST_PGOOD = 0x04
# _C_OSC_STUCK_HIGH: a modulator on-time longer than the period: Osc_in held high
_C_OSC_STUCK_HIGH = 255
# _C_HALF_DEBOUNCE_MS: half the 1 ms fault-assert debounce - a read here is
#                      inside the window
_C_HALF_DEBOUNCE_MS = 0.5 * FAULT_ASSERT_MS
# _C_AFTER_SNAPSHOT_CLKS: how far after a read's first data byte the burst test
#                         lets the timestamp tick - well before the next byte
_C_AFTER_SNAPSHOT_CLKS = 50
# _C_ADDR_TIME: low byte of the 3-byte timestamp bank (0x18-0x1A)
_C_ADDR_TIME = 0x18
# _C_TICK_CLKS: one timestamp tick, 1 ms of clocks
_C_TICK_CLKS = 50_000
# _C_TIME_BURSTS: (start address, byte count, index of TIME's low byte) of reads
#                 that carry the whole TIME bank - one starting in it, the rest
#                 starting outside it, so TIME's low byte is the first, second,
#                 fourth or seventh byte shifted out
_C_TIME_BURSTS = [(_C_ADDR_TIME, 3, 0), (_C_ADDR_TIME - 1, 4, 1), (_C_ADDR_TIME - 3, 6, 3),
                  (ADDR_STRIKE_LEVEL, _C_ADDR_TIME - ADDR_STRIKE_LEVEL + 3, _C_ADDR_TIME - ADDR_STRIKE_LEVEL)]
# _C_STOP_GAP_MS: wait after a probe read for the stop to have happened
_C_STOP_GAP_MS = 0.05


async def _c_read_bytes(dut, address, count):

    """
    Purpose: One SPI read of count bytes from address, as a list of bytes.
    """
    from spi_driver import spi_read
    return list(await spi_read(dut, address, count))


async def _c_otp_stop_delay(dut, model):

    """
    Purpose: Calibration. Raise OTP_trig on a falling edge and time, in clocks,
             how long the debounced over-temperature takes to drop En; also time
             one single-byte read. Then let the fault go and wait until the
             converter is switching again. Returns (stop_clks, read_clks).
    """
    assert int(dut.En.value) == 1, "calibration needs En high"
    await set_knob(dut, model, "OTP_trig", 1)
    raised_ns = get_sim_time("ns")
    fell_ms = await edge_within(dut, "En", rising=False, timeout_ms=SETTLE_FAULT_MS)
    assert fell_ms is not None, "En did not fall after OTP_trig rose"
    stop_clks = round((fell_ms * 1_000_000 - raised_ns) / CLK_PERIOD_NS)
    started_ns = get_sim_time("ns")
    await _c_read_bytes(dut, _C_ADDR_FAULT_FLAGS, 1)
    read_clks = round((get_sim_time("ns") - started_ns) / CLK_PERIOD_NS)
    await set_knob(dut, model, "OTP_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    dut._log.info(f"OTP_trig to En low: {stop_clks} clocks; one-byte read: {read_clks} clocks")
    return stop_clks, read_clks


async def _c_otp_stop_read(dut, model, wait_clks, address, count):

    """
    Purpose: One probe: OTP_trig rises on a falling edge, wait_clks clocks later
             a read of count bytes from address starts, then the stop is let
             happen, the fault is released and the converter is let switch
             again. Returns the bytes read.
    """
    assert int(dut.En.value) == 1, "a probe must start with the converter switching"
    await set_knob(dut, model, "OTP_trig", 1)
    await ClockCycles(dut.clk, wait_clks)
    data = await _c_read_bytes(dut, address, count)
    await wait_ms(dut, model, _C_STOP_GAP_MS)
    assert int(dut.En.value) == 0, f"En still high after the probe at {wait_clks} clocks"
    await set_knob(dut, model, "OTP_trig", 0)
    await settle(dut, model, SETTLE_FAULT_MS)
    return data


async def _c_otp_boundary(dut, model, address, flipped, before_probe=None):

    """
    Purpose: Bisect the offset between OTP_trig rising and a single-byte read of
             address starting, until two adjacent offsets are found: lo, whose
             byte flipped(byte) says was taken before the stop, and hi = lo + 1,
             taken at it. before_probe, if given, is awaited before each probe.
             Returns (lo, hi, stop_clks, probes) with probes mapping each offset
             tried to its byte.
    """
    stop_clks, read_clks = await _c_otp_stop_delay(dut, model)
    lo, hi = stop_clks - read_clks, stop_clks + 10
    probes = {}

    async def probe(offset):
        if before_probe is not None:
            await before_probe()
        probes[offset] = (await _c_otp_stop_read(dut, model, offset, address, 1))[0]
        return flipped(probes[offset])

    assert not await probe(lo), f"read started {read_clks} clocks before the stop already sees it: {probes[lo]:#04x}"
    assert await probe(hi), f"read started after the stop does not see it: {probes[hi]:#04x}"
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if await probe(mid):
            hi = mid
        else:
            lo = mid
    dut._log.info(f"0x{address:02X}: before the stop at offset {lo} ({probes[lo]:#04x}), "
                  f"at it from {hi} ({probes[hi]:#04x})")
    return lo, hi, stop_clks, probes


@cocotb.test(skip=not TELEMETRY)
async def c_fault_flags_otp_uvlo_debounced(dut):

    """
    Purpose: Gap group 2 (FAULT_FLAGS OTP and UVLO against their sources).
             The two bits are the debounced flags the supervisor acts on,
             live, and independent of each other:
             - read 0.5 ms after OTP_trig rises, inside the 1 ms debounce: OTP
               clear (an undebounced bit is already set); after it: set;
             - then UVLO_trig too: 0.5 ms in, UVLO clear and OTP set; after
               it, both set (a UVLO bit hidden under OTP reads clear);
             - OTP_trig released: read at once, inside the 200 us release
               debounce, OTP still set (an undebounced bit has cleared); after
               it, OTP clear while UVLO stays set (a bit that ORs in the
               recorded OTP cause stays set);
             - UVLO_trig released: the same, UVLO still set at once, clear
               after;
             - a 0.8 ms OTP pulse: read during it, OTP clear.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & (_C_FF_OTP | _C_FF_UVLO) == 0, f"FAULT_FLAGS {flags:#04x} with no fault"

    await set_knob(dut, model, "OTP_trig", 1)
    await wait_ms(dut, model, _C_HALF_DEBOUNCE_MS)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert int(dut.En.value) == 1, "En fell inside the OTP debounce"
    assert flags & _C_FF_OTP == 0, f"FAULT_FLAGS {flags:#04x}: OTP set 0.5 ms into its 1 ms debounce"
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_OTP, f"FAULT_FLAGS {flags:#04x} with OTP alone debounced"

    await set_knob(dut, model, "UVLO_trig", 1)
    await wait_ms(dut, model, _C_HALF_DEBOUNCE_MS)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_OTP, \
        f"FAULT_FLAGS {flags:#04x} 0.5 ms into the UVLO debounce, OTP live: wanted OTP only"
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_OTP | _C_FF_UVLO, \
        f"FAULT_FLAGS {flags:#04x} with OTP and UVLO both debounced: wanted both bits"
    await check(dut, model)

    await set_knob(dut, model, "OTP_trig", 0)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_OTP | _C_FF_UVLO, \
        f"FAULT_FLAGS {flags:#04x} at once after OTP_trig fell, inside the release debounce: wanted both bits"
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_UVLO, \
        f"FAULT_FLAGS {flags:#04x} after OTP released, UVLO live: wanted UVLO only"
    await check(dut, model)

    await set_knob(dut, model, "UVLO_trig", 0)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & (_C_FF_OTP | _C_FF_UVLO) == _C_FF_UVLO, \
        f"FAULT_FLAGS {flags:#04x} at once after UVLO_trig fell, inside the release debounce: wanted UVLO"
    await settle(dut, model, SETTLE_FAULT_MS)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & (_C_FF_OTP | _C_FF_UVLO) == 0, f"FAULT_FLAGS {flags:#04x} after both faults released"
    await check(dut, model)

    await FallingEdge(dut.clk)
    dut.OTP_trig.value = 1
    await wait_ms(dut, model, _C_HALF_DEBOUNCE_MS)
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    await ClockCycles(dut.clk, ms_clocks(0.8 * FAULT_ASSERT_MS - _C_HALF_DEBOUNCE_MS))
    await FallingEdge(dut.clk)
    dut.OTP_trig.value = 0
    assert flags & _C_FF_OTP == 0, f"FAULT_FLAGS {flags:#04x}: OTP set during a 0.8 ms pulse"
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def c_fault_flags_cp_is_live_comparator(dut):

    """
    Purpose: Gap group 2 (FAULT_FLAGS CP: the live synchronised comparator, with
             CP high while the modulator is high and while En is low). The
             modulator is held high (on-time beyond the period): after the one
             capped pulse the gate stays low, so with the overcurrent knob set
             the valley comparator is high continuously while the modulator PWM
             is high, and fault_arbiter, which samples at the modulator's rising
             edges, never trips. FAULT_FLAGS must show CP - a bit masked while
             the modulator is high, or one that reports the window trip, reads
             clear. Then an over-temperature stop drops En while CP is high;
             the comparator, gated by En on the board, falls with it, but its
             synchroniser still holds it for a clock or more. Bisection places a
             FAULT_FLAGS read so its snapshot falls on the stop: the first read
             that shows the debounced OTP must still show CP. A CP bit masked by
             the gate-driver enable reads clear there.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert flags & _C_FF_CP == 0, f"FAULT_FLAGS {flags:#04x}: CP set with no overcurrent"

    await FallingEdge(dut.clk)
    dut.osc_on_clks.value = _C_OSC_STUCK_HIGH
    await ClockCycles(dut.clk, 4 * MAX_ON_COUNTS)
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    await ClockCycles(dut.clk, 20)
    assert int(dut.Osc_in.value) == 1 and int(dut.PWM_out.value) == 0, "modulator not held high"
    assert int(dut.En.value) == 1 and int(dut.CP_trig.value) == 1, "valley comparator not high while enabled"
    flags = await read_register(dut, _C_ADDR_FAULT_FLAGS)
    assert int(dut.En.value) == 1, "the converter stopped with the modulator held high"
    assert flags == _C_FF_CP, \
        f"FAULT_FLAGS {flags:#04x} with CP high and the modulator high: wanted CP alone"

    async def cp_high():
        assert int(dut.CP_trig.value) == 1, "valley comparator not high before a probe"

    lo, hi, _, probes = await _c_otp_boundary(
        dut, model, _C_ADDR_FAULT_FLAGS, lambda byte: bool(byte & _C_FF_OTP), before_probe=cp_high)
    assert probes[lo] & _C_FF_CP, f"FAULT_FLAGS {probes[lo]:#04x} just before the stop: CP clear while enabled"
    assert probes[hi] & _C_FF_CP, \
        f"FAULT_FLAGS {probes[hi]:#04x} on the clock the stop drops En: CP clear, the synchronised comparator is still high"

    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    await ClockCycles(dut.clk, 10)
    await FallingEdge(dut.clk)
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    model.ramp_restarted()
    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def c_status_pgood_same_clock_as_state(dut):

    """
    Purpose: Gap group 2 (STATUS power-good bit against PGOOD itself). PGOOD
             falls on the clock the supervisor leaves S_RUN, so every STATUS
             snapshot that shows a state other than S_RUN shows the power-good
             bit clear. Bisection places a STATUS read so its snapshot falls on
             an over-temperature stop; then, with PGOOD qualified, the read on
             the stop must show S_OFF with power-good clear, and the read a
             clock earlier S_RUN with it set. A bit fed the registered LED copy
             lags a clock and reads S_OFF with power-good still set.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    async def running():
        state = (await read_register(dut, ADDR_STATUS)) & 0x3
        assert state == S_RUN, f"STATUS state {state} before a probe, wanted S_RUN"

    lo, hi, _, probes = await _c_otp_boundary(
        dut, model, ADDR_STATUS, lambda byte: (byte & 0x3) != S_RUN, before_probe=running)
    for offset, status in probes.items():
        assert not (status & _C_ST_PGOOD and status & 0x3 != S_RUN), \
            f"STATUS {status:#04x} at offset {offset}: power-good set outside S_RUN"

    for offset, on_stop in [(hi, True), (lo, False)]:
        await wait_ms(dut, model, SETTLE_PGOOD_MS)
        assert int(dut.PGOOD.value) == 1, "PGOOD not qualified before the probe"
        status = (await _c_otp_stop_read(dut, model, offset, ADDR_STATUS, 1))[0]
        if on_stop:
            assert status & 0x3 != S_RUN, f"STATUS {status:#04x}: the read on the stop no longer sees it"
            assert status & _C_ST_PGOOD == 0, \
                f"STATUS {status:#04x} on the clock the converter left S_RUN: power-good still set"
        else:
            assert status & 0x3 == S_RUN and status & _C_ST_PGOOD, \
                f"STATUS {status:#04x} a clock before the stop: wanted S_RUN with power-good"

    await settle(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    await check_sva(dut, failures_before)




async def _c_read_at(dut, target_ns, address, count):

    """
    Purpose: Wait until the simulation time target_ns and start a read of count
             bytes from address there; the bytes.
    """
    now = int(get_sim_time("ns"))
    assert target_ns > now, f"read due at {target_ns} ns, simulation already at {now} ns"
    await Timer(target_ns - now, units="ns")
    return await _c_read_bytes(dut, address, count)


def _c_time_in(data, index):

    """
    Purpose: The 24-bit timestamp held by data[index:index + 3], low byte first.
    """
    return data[index] | (data[index + 1] << 8) | (data[index + 2] << 16)


@cocotb.test(skip=not TELEMETRY)
async def c_burst_time_bytes_from_first_byte_snapshot(dut):

    """
    Purpose: Gap group 1 (multi-byte read snapshot, reads that start outside
             the TIME bank, a source changing during the read). The timestamp
             ticks once a millisecond, at a fixed clock of each 1 ms. Reads
             are started at a fixed offset into successive ticks, so the tick
             count since the first read is known; bisection over the offset
             finds the two adjacent clocks lo and hi = lo + 1 at which a TIME
             read's first data byte falls just before and just on a tick.
             Then:
             (a) reads carrying the whole TIME bank, starting at 0x18, 0x17,
                 0x15 and 0x12, are started at lo and at hi: each must give the
                 count a TIME read gives there (old at lo, new at hi) - every
                 one is frozen at its own first data byte, whatever the start
                 address. A snapshot taken a clock after the first byte is
                 loaded gives the new count at lo already.
             (b) the same reads are started so the tick lands 50 clocks after
                 their first data byte, before any later byte is shifted out:
                 each must give the old count, and a TIME read right after
                 gives the new one. A TIME byte taken live, or from a snapshot
                 released or retaken after the first byte, gives the new count.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    tick_ns = _C_TICK_CLKS * CLK_PERIOD_NS

    await RisingEdge(dut.clk)
    origin = int(get_sim_time("ns")) + tick_ns
    base = _c_time_in(await _c_read_at(dut, origin, _C_ADDR_TIME, 3), 0)
    ticks = 0

    async def advance_at(offset, address=_C_ADDR_TIME, count=3, index=0):
        nonlocal ticks
        ticks += 1
        data = await _c_read_at(dut, origin + ticks * tick_ns + offset * CLK_PERIOD_NS, address, count)
        return (_c_time_in(data, index) - base - ticks) & 0xFFFFFF

    lo, hi = 0, _C_TICK_CLKS - 1
    assert await advance_at(lo) == 0, "TIME read at the origin's phase a whole tick later is not one tick on"
    assert await advance_at(hi) == 1, "no tick boundary inside one millisecond of reads"
    while hi - lo > 1:
        mid = (lo + hi) // 2
        step = await advance_at(mid)
        assert step in (0, 1), f"TIME {step} ticks off the count at offset {mid}: not one tick a millisecond"
        if step:
            hi = mid
        else:
            lo = mid
    dut._log.info(f"a TIME read started {lo} clocks into a tick sees the old count, from {hi} the new")

    for offset, wanted in [(lo, 0), (hi, 1)]:
        for address, count, index in _C_TIME_BURSTS:
            step = await advance_at(offset, address, count, index)
            assert step == wanted, \
                (f"read of {count} bytes from 0x{address:02X} started {offset} clocks into a tick: TIME "
                 f"{step} ticks on, a TIME read started there gives {wanted}")

    for address, count, index in _C_TIME_BURSTS:
        step = await advance_at(hi - _C_AFTER_SNAPSHOT_CLKS, address, count, index)
        after = (await read_register(dut, _C_ADDR_TIME, 3) - base - ticks) & 0xFFFFFF
        assert after == 1, f"TIME {after} ticks on right after the read: the tick did not land inside it"
        assert step == 0, \
            (f"read of {count} bytes from 0x{address:02X}: TIME {step} ticks on, the tick came "
             f"{_C_AFTER_SNAPSHOT_CLKS} clocks after its first data byte")

    await check_sva(dut, failures_before)


# Groups 1 and 2 of the pmic_top gap decisions (batch D) follow:
#   group 1 - "fault log contents untested for: OTP and UVLO together, ...":
#             OTP and UVLO stopping the converter on the same clock, recorded
#             together from a fresh record, neither outranking the other
#   group 2 - "PGOOD qualification and drop are not checked to the cycle at
#             pmic_top, and no test has CP, UVLO, a window trip, strikes
#             outstanding or a latch while the rail is good in S_RUN, or checks
#             PGOOD stays low in S_SS; switch_supply is not checked on a latch
#             with the rail good"
# The PGOOD tests read only the harness ports: Osc_in (the modulator as the
# CPLD receives it), PWM_out, En, PGOOD, switch_supply, latch_out and CP_trig.

from cocotb.triggers import ReadOnly
from top_constants import OSC_PERIOD_CLKS as D_OSC_PERIOD_CLKS

# D_PGOOD_QUAL_CYCLES: PGOOD's qualification in switching cycles - the 4050 of
#                      PGOOD_DELAY_EXACT_MS (ms_to_sw_cycles(9))
D_PGOOD_QUAL_CYCLES = round(PGOOD_DELAY_EXACT_MS / CYCLE_MS)
# D_RAIL_RETURN_PHASE: clocks after a modulator pulse ends at which the rail
#                      comparator returns, well inside the low phase, so the
#                      pulse ends that follow are unambiguous
D_RAIL_RETURN_PHASE = 10
# D_ON_TIMES: modulator on-times for the qualification test - two under the
#             ceiling and one above it, where the gate pulse is cut short
D_ON_TIMES = [OSC_ON_NOMINAL, 30, OSC_ON_ABOVE_CEILING]
# D_STOP_WATCH_CLKS: clocks watched clock by clock around a stop
D_STOP_WATCH_CLKS = 3000
# D_FAULT_LEAD_MS: how far into a fault flag's 1 ms debounce the clock-by-clock
#                  watch starts
D_FAULT_LEAD_MS = 0.9
# D_FAULT_WATCH_CLKS: clocks watched from D_FAULT_LEAD_MS, past the debounce
D_FAULT_WATCH_CLKS = ms_clocks(0.3)
# D_STOP_PINS: the pins sampled clock by clock around a stop
D_STOP_PINS = ["En", "PGOOD", "switch_supply", "latch_out"]
# D_SS_SLOW_CYCLES_PER_STEP: ramp cycles per soft-start step - the slowest, a
#                            ramp of about 10 ms, longer than the 9 ms qualification
D_SS_SLOW_CYCLES_PER_STEP = 255
# D_SS_POLL_MS: STATUS poll interval through that ramp
D_SS_POLL_MS = 0.25
# D_SS_LIMIT_MS: how long after the switch's debounce the ramp must have ended
D_SS_LIMIT_MS = 15
# D_CP_GAP_PERIODS: switching periods between the one faulted cycle and the
#                   11-of-16 pattern, so no 16-cycle window holds both
D_CP_GAP_PERIODS = 20
# D_CP_WINDOW_MS: how long the valley comparator fires below the trip threshold
D_CP_WINDOW_MS = 2


async def _d_watch_pins(dut, names, clocks, samples):

    """
    Purpose: Sample the named pins once per clock, settled after each rising
             edge, for a number of clocks; appends one dict per clock.
    """
    for _ in range(clocks):
        await RisingEdge(dut.clk)
        await ReadOnly()
        samples.append({name: int(getattr(dut, name).value) for name in names})


def _d_first_change(samples, name):

    """
    Purpose: Index of the first sample in which a pin differs from its value in
             the first sample, or None if it never changes.
    """
    for index, sample in enumerate(samples):
        if sample[name] != samples[0][name]:
            return index
    return None


async def _d_stop_samples(dut, action, clocks):

    """
    Purpose: Run a board action while the stop pins are sampled clock by clock;
             returns the samples, the first taken on the clock after the watch
             starts.
    """
    samples = []
    watch = cocotb.start_soon(_d_watch_pins(dut, D_STOP_PINS, clocks, samples))
    await action()
    await watch
    return samples


def _d_check_stop(samples, why, pgood_lag):

    """
    Purpose: PGOOD was high and falls exactly pgood_lag clocks after En (0: the
             same clock), switch_supply equals PGOOD on every clock, and the
             strike latch is never set while PGOOD is still high.
    """
    assert samples[0]["En"] == 1 and samples[0]["PGOOD"] == 1, \
        f"{why}: watch started with En={samples[0]['En']} PGOOD={samples[0]['PGOOD']}, wanted both high"
    en_fall    = _d_first_change(samples, "En")
    pgood_fall = _d_first_change(samples, "PGOOD")
    assert en_fall is not None, f"{why}: En never fell"
    assert pgood_fall is not None, f"{why}: PGOOD never fell"
    assert pgood_fall - en_fall == pgood_lag, \
        (f"{why}: PGOOD fell {pgood_fall - en_fall} clock(s) after En, wanted {pgood_lag} - "
         "PGOOD must fall on the clock the supervisor leaves S_RUN")
    for index, sample in enumerate(samples):
        assert sample["switch_supply"] == sample["PGOOD"], \
            f"{why}: clock {index}: switch_supply={sample['switch_supply']} PGOOD={sample['PGOOD']}"
        assert not (sample["latch_out"] and sample["PGOOD"]), \
            f"{why}: clock {index}: strike latch set with PGOOD still high"


async def _d_requalify(dut, model, why):

    """
    Purpose: Wait out the PGOOD qualification and check the board with PGOOD
             expected high.
    """
    await wait_ms(dut, model, SETTLE_PGOOD_MS)
    await check(dut, model, pgood_settled=True)
    assert int(dut.PGOOD.value) == 1, f"PGOOD did not qualify {why}"


async def _d_fresh_record(dut, model):

    """
    Purpose: Reset button, then a settled S_RUN with an empty fault record.
    """
    await press_reset_button(dut, model)
    await bring_up(dut, model, pgood=False)
    record = await read_fault_log(dut)
    assert record == 0, f"fault log {record:#04x} after reset and start-up, before any fault"


async def _d_clear_faults(dut, model):

    """
    Purpose: Drop OTP and UVLO and let their debounce pass.
    """
    await both_faults_at_once(dut, model, 0)
    await wait_ms(dut, model, SETTLE_FAULT_MS)


async def _d_single_fault(dut, model, knob):

    """
    Purpose: From S_RUN with an empty record: one fault flag stops the
             converter; read the fault log once it is debounced, then release.
    """
    await set_knob(dut, model, knob, 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    record = await read_fault_log(dut)
    await _d_clear_faults(dut, model)
    return record


@cocotb.test(skip=not TELEMETRY)
async def fault_log_otp_uvlo_both_from_reset(dut):

    """
    Purpose: Gap group 1 (OTP and UVLO together). The fault record keeps every
             cause that stopped the converter since reset, so each case starts
             from a reset and an empty record: OTP alone and UVLO alone give
             their own, different records; OTP and UVLO qualifying on the same
             clock, and so stopping the converter together, give exactly the
             union of the two. A log in which UVLO outranks OTP (OTP recorded
             only without UVLO), or OTP outranks UVLO, loses one cause and
             reads only the other's record.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)

    await _d_fresh_record(dut, model)
    log_otp = await _d_single_fault(dut, model, "OTP_trig")
    await _d_fresh_record(dut, model)
    log_uvlo = await _d_single_fault(dut, model, "UVLO_trig")
    assert log_otp != 0, "fault log empty after an over-temperature stop"
    assert log_uvlo != 0, "fault log empty after an undervoltage stop"
    assert log_otp != log_uvlo, f"fault log {log_otp:#04x} the same for OTP and UVLO"
    both = log_otp | log_uvlo

    await _d_fresh_record(dut, model)
    await both_faults_at_once(dut, model, 1)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    record = await read_fault_log(dut)
    assert record == both, \
        f"fault log {record:#04x} with OTP and UVLO on the same clock, wanted {both:#04x} (OTP {log_otp:#04x} | UVLO {log_uvlo:#04x})"
    await _d_clear_faults(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def pgood_qualifies_on_pulse_ends_exact(dut):

    """
    Purpose: Gap group 2 (PGOOD qualification to the cycle). pgood_gen counts
             a qualifying switching cycle at the end of each pulse of the
             synchronised modulator PWM. The rail comparator is dropped for
             one clock and returns D_RAIL_RETURN_PHASE clocks after a modulator
             pulse ends; PGOOD must rise exactly 4050 modulator periods after
             that pulse end, plus the synchroniser lag - the same lag the gate
             shows on a rising edge (PWM_out is a one-register copy of the
             synchronised PWM, so PWM_out rise - Osc_in rise = that lag + 1,
             and the counted pulse end is one register past the synchroniser
             too). Run with on-times 50, 30 and 100 (above the ceiling, the
             gate cut short). Counting at high-side turn-on (inverted PWM)
             moves the rise by the low phase; counting on the raw Osc_in pin
             makes it two clocks early; counting on falling edges of the gate
             PWM_out makes it a clock late, and 16 clocks early once the gate
             is cut.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await RisingEdge(dut.Osc_in)
    osc_rise_ns = get_sim_time("ns")
    await RisingEdge(dut.PWM_out)
    gate_lag = round((get_sim_time("ns") - osc_rise_ns) / CLK_PERIOD_NS)
    dut._log.info(f"gate lag behind the modulator: {gate_lag} clocks")

    for on_clks in D_ON_TIMES:
        dut.osc_on_clks.value = on_clks
        await ClockCycles(dut.clk, 3 * D_OSC_PERIOD_CLKS)
        await FallingEdge(dut.Osc_in)
        pulse_end_ns = get_sim_time("ns")
        await ClockCycles(dut.clk, D_RAIL_RETURN_PHASE - 1)
        await set_knob(dut, model, "PGOOD_comp", 0)
        await set_knob(dut, model, "PGOOD_comp", 1)
        await ClockCycles(dut.clk, 5)
        assert int(dut.PGOOD.value) == 0, f"on-time {on_clks}: PGOOD survived a one-clock rail drop-out"

        rise_ms = await edge_within(dut, "PGOOD", rising=True, timeout_ms=PGOOD_DELAY_EXACT_MS + 1)
        assert rise_ms is not None, f"on-time {on_clks}: PGOOD did not requalify"
        after_clks = round((rise_ms * 1_000_000 - pulse_end_ns) / CLK_PERIOD_NS)
        wanted_clks = D_PGOOD_QUAL_CYCLES * D_OSC_PERIOD_CLKS + gate_lag
        periods, phase = divmod(after_clks - gate_lag, D_OSC_PERIOD_CLKS)
        assert after_clks == wanted_clks, \
            (f"on-time {on_clks}: PGOOD rose {after_clks} clocks after the pulse end before the rail "
             f"returned ({periods} periods + {phase} clocks past the synchroniser lag of {gate_lag}), "
             f"wanted {wanted_clks}: {D_PGOOD_QUAL_CYCLES} periods, rising with the end of a pulse")
        await ClockCycles(dut.clk, 5)                     # pgood_LED follows a clock later
        await check(dut, model, pgood_settled=True)

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await ClockCycles(dut.clk, 3 * D_OSC_PERIOD_CLKS)
    await check(dut, model, pgood_settled=True)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def pgood_drop_on_fault_stop_exact(dut):

    """
    Purpose: Gap group 2 (PGOOD drop to the cycle; UVLO while the rail is
             good). From S_RUN with PGOOD high, an over-temperature stop, an
             undervoltage stop and a keyed host disable each take En down
             combinationally on the clock the input is seen, and the supervisor
             leaves S_RUN on the next edge: PGOOD must fall exactly one clock
             after En - the same clock for all three causes - and
             switch_supply must equal PGOOD on every clock. PGOOD then
             requalifies after each recovery. A rail-in-window input also
             masked by the debounced UVLO drops PGOOD with En on the UVLO
             stop, a clock before the supervisor's exit.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model)

    for knob in ["OTP_trig", "UVLO_trig"]:
        await set_knob(dut, model, knob, 1)
        await wait_ms(dut, model, D_FAULT_LEAD_MS * FAULT_ASSERT_MS)
        samples = await _d_stop_samples(dut, lambda: ClockCycles(dut.clk, 1), D_FAULT_WATCH_CLKS)
        _d_check_stop(samples, f"{knob} stop", 1)
        await wait_ms(dut, model, SETTLE_FAULT_MS)
        await check(dut, model)
        await set_knob(dut, model, knob, 0)
        await settle(dut, model, SETTLE_FAULT_MS)
        await _d_requalify(dut, model, f"after the {knob} stop")

    samples = await _d_stop_samples(dut, lambda: host_disable(dut, model), D_STOP_WATCH_CLKS)
    _d_check_stop(samples, "host disable", 1)
    await wait_ms(dut, model, 0.1)
    await check(dut, model)
    await host_enable(dut, model)
    await settle(dut, model, SETTLE_FAULT_MS)
    await _d_requalify(dut, model, "after the host re-enable")

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def pgood_strikes_to_latch_with_rail_good(dut):

    """
    Purpose: Gap group 2 (window trip, strikes outstanding and a latch while
             the rail is good; switch_supply on a latch). From S_RUN with
             PGOOD high, three overcurrent episodes: the first two trip the
             run window, take a strike each and come back; with a strike (then
             two) outstanding PGOOD must requalify normally. On each trip
             PGOOD falls on the very clock En does - the supervisor's exit
             from S_RUN, which is what takes En down - not a clock before it
             on the window trip itself. The third trip reaches MAX_STRIKES and
             latches: switch_supply equals PGOOD on every clock around it, and
             the strike latch is never set while PGOOD is still high.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model)

    for episode in range(1, MAX_STRIKES + 1):
        samples = await _d_stop_samples(dut, lambda: trip_once(dut, model), D_STOP_WATCH_CLKS)
        _d_check_stop(samples, f"overcurrent trip {episode}", 0)
        if episode < MAX_STRIKES:
            await wait_ms(dut, model, SETTLE_HICCUP_MS * episode)
            await check(dut, model)
            await _d_requalify(dut, model, f"with {episode} strike(s) outstanding")
            assert model.strikes == episode

    assert model.latch_out == 1
    assert _d_first_change(samples, "latch_out") is not None, "latch_out did not rise on the last trip"
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    assert int(dut.switch_supply.value) == 0 and int(dut.PGOOD.value) == 0

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def pgood_holds_through_cp_excursions(dut):

    """
    Purpose: Gap group 2 (CP while the rail is good in S_RUN). With PGOOD high,
             the valley-current comparator fires without tripping the run
             window: a whole faulted switching cycle, then 11 faulted cycles of
             every 16 for 2 ms, one short of the 12-of-16 trip. CP_trig is seen
             high many times; PGOOD must not fall once, and no strike is
             taken. A pgood_gen that reads a live comparator as 'rail not
             good' drops PGOOD on the first CP_trig.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model)

    cp_rises = []

    async def count_cp():
        while True:
            await RisingEdge(dut.CP_trig)
            cp_rises.append(get_sim_time("ns"))

    counter = cocotb.start_soon(count_cp())
    pgood_drop = cocotb.start_soon(edge_within(dut, "PGOOD", rising=False,
                                               timeout_ms=D_CP_WINDOW_MS + 0.5))
    await pulse_knob(dut, "overcurrent", D_OSC_PERIOD_CLKS)
    await ClockCycles(dut.clk, D_CP_GAP_PERIODS * D_OSC_PERIOD_CLKS)
    dut.oc_per16.value = TRIP_RUN_DEFAULT - 1
    await wait_ms(dut, model, D_CP_WINDOW_MS)
    dut.oc_per16.value = 0
    dropped = await pgood_drop
    counter.kill()

    assert len(cp_rises) > 10, f"CP_trig rose only {len(cp_rises)} times: the stimulus missed the valley"
    assert dropped is None, f"PGOOD fell at {dropped:.4f} ms while CP_trig fired below the trip threshold"
    await check(dut, model, pgood_settled=True)
    assert model.strikes == 0

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def pgood_low_through_slow_soft_start(dut):

    """
    Purpose: Gap group 2 (PGOOD stays low in S_SS). With 255 cycles per ramp
             step the soft start lasts about 10 ms, longer than the 9 ms
             qualification, with the rail good all the way. STATUS is polled
             every 0.25 ms from the switch's debounce until it shows S_RUN:
             at every poll that still shows S_SS PGOOD must be low, and PGOOD
             may rise only a full qualification (4050 cycles) after the last
             poll that showed S_SS - it counts from S_RUN entry, not from the
             start of the ramp. A pgood_gen also qualified on S_SS raises PGOOD
             about 9 ms into the ramp, still in S_SS (and pmic_top_sva's
             PGOOD-only-in-S_RUN claim fires).
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
    from board import bytes_le
    from top_constants import FAST_HICCUP_BASE, FAST_CLEAN_RUN

    model = SupervisorModel()
    failures_before = await start(dut, model)

    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
            + bytes_le(FAST_HICCUP_BASE, 3) + [D_SS_SLOW_CYCLES_PER_STEP] + bytes_le(FAST_CLEAN_RUN, 3))
    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
    await set_knob(dut, model, "en_from_switch", 1)
    pgood_rise = cocotb.start_soon(edge_within(dut, "PGOOD", rising=True,
                                               timeout_ms=SWITCH_DEBOUNCE_MS + D_SS_LIMIT_MS + SETTLE_PGOOD_MS))
    await Timer(int(SWITCH_DEBOUNCE_MS * 1_000_000), units="ns")

    first_ss_ms, last_ss_ms = None, None
    deadline_ms = get_sim_time("ns") / 1_000_000 + D_SS_LIMIT_MS
    while get_sim_time("ns") / 1_000_000 < deadline_ms:
        await Timer(int(D_SS_POLL_MS * 1_000_000), units="ns")
        poll_ms = get_sim_time("ns") / 1_000_000
        state = (await read_register(dut, ADDR_STATUS)) & 0x3
        if state == S_RUN:
            break
        if state == S_SS:
            first_ss_ms = poll_ms if first_ss_ms is None else first_ss_ms
            last_ss_ms = poll_ms
            assert int(dut.PGOOD.value) == 0, f"PGOOD high at {poll_ms:.4f} ms with STATUS in S_SS"
            assert int(dut.switch_supply.value) == 0, f"switch_supply high at {poll_ms:.4f} ms in S_SS"
    assert state == S_RUN, f"STATUS state {state} {D_SS_LIMIT_MS} ms after the debounce, the ramp never ended"
    assert last_ss_ms is not None, "STATUS never showed S_SS"
    dut._log.info(f"S_SS seen from {first_ss_ms:.4f} to {last_ss_ms:.4f} ms")

    rose_ms = await pgood_rise
    assert rose_ms is not None, "PGOOD did not qualify after the slow ramp"
    assert rose_ms >= last_ss_ms + PGOOD_DELAY_EXACT_MS - CYCLE_MS, \
        (f"PGOOD rose at {rose_ms:.4f} ms, only {rose_ms - last_ss_ms:.4f} ms after STATUS last showed S_SS "
         f"({last_ss_ms:.4f} ms): the qualification did not start at S_RUN entry")
    assert int(dut.switch_supply.value) == 1, "switch_supply did not follow PGOOD after the slow ramp"

    await check_sva(dut, failures_before)


# ==============================================================================
# Gap group 2 of the pmic_top gap decisions (batch E) follows: the ramp and gate
# path, untested for "ramp steps against the modulator edges to the clock,
# MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default,
# PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or
# a host disable while En is still high". Group 1 (synchroniser and filter reset
# values) is not closed here: the synchronised values never reach a top-level
# port - see the run's answer.
#
# Every gate pulse is recorded edge by edge and compared with the modulator
# pulse that caused it, to the clock: PWM_out rises _E_GATE_LATENCY_CLKS after
# Osc_in (two synchroniser stages and pwm_mask's output register) and is the
# modulator's pulse, cut to the soft-start ceiling + 1 clocks when longer.
# ==============================================================================

# _E_GATE_LATENCY_CLKS: Osc_in edge to PWM_out edge - the modulator's two
#                       synchroniser stages, then pwm_mask's registered output
_E_GATE_LATENCY_CLKS = 3
# _E_OSC_UNDER_FLOOR: a modulator on-time below the soft-start floor
#                     (MIN_ON_COUNTS), so pwm_mask passes it whole in every
#                     state - the gate pulse must be the modulator's exactly
_E_OSC_UNDER_FLOOR = 10
# _E_SLOW_CYCLES_PER_STEP: a ramp step length above the reset default of 16
_E_SLOW_CYCLES_PER_STEP = 20
# _E_SLOW_STEPS_CHECKED: ramp steps whose pulse count the slow-ramp test checks
_E_SLOW_STEPS_CHECKED = 4
# _E_OSC_PERIOD_CLKS: the modulator period in clocks (pmic_top_harness)
from top_constants import OSC_PERIOD_CLKS as _E_OSC_PERIOD_CLKS


def _e_pulses(edges):

    """
    Purpose: (rise_ns, fall_ns) pairs from a list of (time_ns, level) edges; a
             pulse whose rise was not recorded is dropped.
    """
    pulses, rise = [], None
    for time_ns, level in edges:
        if level:
            rise = time_ns
        elif rise is not None:
            pulses.append((rise, time_ns))
            rise = None
    return pulses


async def _e_record_edges(dut, signal_name, store):

    """
    Purpose: Append (time_ns, level) for every change of a top-level port,
             until killed.
    """
    from cocotb.triggers import Edge
    signal = getattr(dut, signal_name)
    while True:
        await Edge(signal)
        store.append((get_sim_time("ns"), int(signal.value)))


class _ERecorder():

    """
    Purpose: Records Osc_in, PWM_out and En edges in the background between
             start() and stop().
    """

    def __init__(self, dut):
        """Purpose: Hold the DUT and an empty edge list for Osc_in, PWM_out and En."""
        self.dut   = dut
        self.edges = {"Osc_in": [], "PWM_out": [], "En": []}
        self.tasks = []

    def start(self):
        """Purpose: Start one edge recorder per watched pin."""
        self.tasks = [cocotb.start_soon(_e_record_edges(self.dut, name, store))
                      for name, store in self.edges.items()]

    def stop(self):
        """Purpose: Stop the recorders and return the modulator and gate pulses seen."""
        for task in self.tasks:
            task.kill()
        return _e_pulses(self.edges["Osc_in"]), _e_pulses(self.edges["PWM_out"])


def _e_clocks(time_ns):
    """Purpose: A simulation time in ns as a whole number of system clocks."""
    return round(time_ns / CLK_PERIOD_NS)


def _e_expect_gate_follows(osc, pwm, where):

    """
    Purpose: Every gate pulse is the modulator pulse that caused it, whole and
             _E_GATE_LATENCY_CLKS later, and there is no other gate pulse.
             The first and last modulator pulses of the recording are left
             out, as they may be cut by its ends. Fails with the first
             mismatches.
    """
    lag = _E_GATE_LATENCY_CLKS * CLK_PERIOD_NS
    inner = osc[1:-1]
    assert len(inner) >= 5, f"{where}: only {len(inner)} modulator pulses recorded"
    gate = set(pwm)
    missing = [(_e_clocks(r), _e_clocks(f - r)) for r, f in inner if (r + lag, f + lag) not in gate]
    first, last = inner[0][0] + lag, inner[-1][1] + lag
    wanted = {(r + lag, f + lag) for r, f in inner}
    extra = [(_e_clocks(r), _e_clocks(f - r)) for r, f in pwm
             if first <= r <= last and (r, f) not in wanted]
    assert not missing and not extra, \
        (f"{where}: gate pulses differ from the modulator's, delayed {_E_GATE_LATENCY_CLKS} clocks - "
         f"modulator pulses (start clock, width) with no matching gate pulse {missing[:6]}; "
         f"gate pulses with no matching modulator pulse {extra[:6]}")


def _e_expect_ramp(osc, pwm, cycles_per_step, count, where):

    """
    Purpose: The first count gate pulses of a soft start whose first modulator
             pulse is osc[0]: gate pulse k starts _E_GATE_LATENCY_CLKS after
             modulator pulse k, and is cut at the ceiling in force for it plus
             one clock. The ceiling starts at the floor and steps up by one
             after every cycles_per_step pulses have ended, until MAX_ON.
    """
    assert len(osc) >= count and len(pwm) >= count, \
        f"{where}: {len(osc)} modulator and {len(pwm)} gate pulses recorded, wanted {count}"
    wrong = []
    for k in range(count):
        ceiling = min(MIN_ON_COUNTS + k // cycles_per_step, MAX_ON_COUNTS)
        latency = _e_clocks(pwm[k][0] - osc[k][0])
        width   = _e_clocks(pwm[k][1] - pwm[k][0])
        if latency != _E_GATE_LATENCY_CLKS or width != ceiling + 1:
            wrong.append(f"pulse {k}: latency {latency}, width {width}, wanted "
                         f"{_E_GATE_LATENCY_CLKS} and {ceiling + 1}")
    assert not wrong, f"{where}: ramp gate pulses wrong:\n" + "\n".join(wrong[:8])


async def _e_write_off_bank(dut, cycles_per_step):

    """
    Purpose: The fast-timer bank of configure_fast_timers, but with the given
             ramp step length - one keyed frame, written in S_OFF.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
    from board import bytes_le
    from top_constants import FAST_HICCUP_BASE, FAST_CLEAN_RUN
    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
            + bytes_le(FAST_HICCUP_BASE, 3) + [cycles_per_step] + bytes_le(FAST_CLEAN_RUN, 3))
    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)


async def _e_start_aligned_ramp(dut, model):

    """
    Purpose: Enter soft start with the modulator stopped, then start it at
             the beginning of a period, so the first modulator pulse of the
             ramp is a whole one and the ramp's first step is known. The
             modulator's free-running counter keeps its phase while stopped:
             it is found from a pulse's falling edge (position OSC_ON there)
             and the on-time is raised in the low phase that follows.
             Returns a recorder already running from before that pulse.
    """
    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
    await FallingEdge(dut.Osc_in)
    fall_ns = get_sim_time("ns")
    await FallingEdge(dut.clk)
    dut.osc_on_clks.value = 0

    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SWITCH_DEBOUNCE_MS + 1)
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3} with the modulator stopped, wanted S_SS"
    assert int(dut.En.value) == 1 and int(dut.PWM_out.value) == 0, \
        "soft start with the modulator stopped: wanted En high and no gate pulse"

    while True:
        await FallingEdge(dut.clk)
        position = (OSC_ON_ABOVE_CEILING
                    + _e_clocks(get_sim_time("ns") - CLK_PERIOD_NS // 2 - fall_ns)) % _E_OSC_PERIOD_CLKS
        if OSC_ON_ABOVE_CEILING <= position <= _E_OSC_PERIOD_CLKS - 2:
            break
    recorder = _ERecorder(dut)
    recorder.start()
    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
    model.ramp_restarted()
    return recorder


@cocotb.test(skip=not TELEMETRY)
async def gate_ramp_steps_after_each_pulse(dut):

    """
    Purpose: AI-written, gap group 2 (ramp steps against the modulator edges,
             PWM_out latency). With one cycle per ramp step and a modulator
             pulse above every ceiling, each gate pulse of the soft start is
             cut at its ceiling + 1, so the gate widths spell out the ramp:
             the first whole pulse of the ramp at the floor (MIN_ON_COUNTS + 1
             clocks), each later one a clock wider, up to MAX_ON + 1, every
             one starting exactly _E_GATE_LATENCY_CLKS after the modulator.
             A ramp that counts its cycles and widens the ceiling as a pulse
             turns on, instead of after it has ended, widens the very first
             pulse; a gate path with another latency starts each pulse at
             another clock.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    recorder = await _e_start_aligned_ramp(dut, model)
    steps = MAX_ON_COUNTS - MIN_ON_COUNTS + 1
    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * (steps + 6))
    osc, pwm = recorder.stop()
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    _e_expect_ramp(osc, pwm, 1, steps + 4, "one cycle per step")

    await settle(dut, model, 0.5)
    await check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def gate_ramp_slower_than_default_step(dut):

    """
    Purpose: AI-written, gap group 2 (cycles_per_step above the default). The
             host sets a ramp step length of _E_SLOW_CYCLES_PER_STEP switching
             cycles, more than the reset default of 16; it reads back, and the
             soft start then holds each ceiling for exactly that many gate
             pulses - checked pulse by pulse over the first steps, with a
             modulator pulse above every ceiling so each gate pulse shows its
             ceiling + 1. A step length capped at the default steps after 16
             pulses. The converter then reaches S_RUN at the time the model
             computes from the slower ramp.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await _e_write_off_bank(dut, _E_SLOW_CYCLES_PER_STEP)
    model.fast_timers()
    model.cycles_per_step = _E_SLOW_CYCLES_PER_STEP
    readback = await read_register(dut, ADDR_CYC_PER_STEP)
    assert readback == _E_SLOW_CYCLES_PER_STEP, \
        f"CYC_PER_STEP read back {readback}, wrote {_E_SLOW_CYCLES_PER_STEP}"

    recorder = await _e_start_aligned_ramp(dut, model)
    count = _E_SLOW_STEPS_CHECKED * _E_SLOW_CYCLES_PER_STEP + 2
    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * (count + 3))
    osc, pwm = recorder.stop()
    _e_expect_ramp(osc, pwm, _E_SLOW_CYCLES_PER_STEP, count,
                   f"{_E_SLOW_CYCLES_PER_STEP} cycles per step")
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_SS, f"STATUS state {status & 0x3} early in a slowed ramp, wanted S_SS"

    await settle(dut, model, 0.5)
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def gate_max_on_zero_write(dut):

    """
    Purpose: AI-written, gap group 2 (MAX_ON written as 0). A host write of
             MAX_ON = 0 is committed as reg_file's clamped limit, which reads
             back below the 75 % default; the next soft start takes that
             limit as its ceiling, so in S_RUN a modulator pulse above every
             ceiling is cut at the read-back limit + 1 clocks, and never at
             the default MAX_ON + 1. A zero treated as "no limit set" and
             replaced by the default ceiling at soft_start gives MAX_ON + 1.
             The converter still completes the ramp and runs.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    await write_live_thresholds(dut, max_on=0)
    limit = await read_register(dut, ADDR_MAX_ON)
    assert MIN_ON_COUNTS <= limit < MAX_ON_COUNTS, \
        f"MAX_ON written as 0 read back {limit}: wanted a clamped limit below the default {MAX_ON_COUNTS}"

    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)
    for _ in range(3):
        width = await measure_pulse(dut, "PWM_out")
        assert width == limit + 1, \
            f"MAX_ON written as 0 (read back {limit}): S_RUN gate pulse {width} clocks, wanted {limit} + 1"
    dut.osc_on_clks.value = OSC_ON_NOMINAL

    await write_live_thresholds(dut)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def gate_pwm_through_overcurrent_to_latch(dut):

    """
    Purpose: AI-written, gap group 2 (PWM_out with CP, a window trip and the
             latch while En is still high). The gate cut on a fault is En's
             job, not pwm_mask's: through a persistent overcurrent - the
             valley comparator CP_trig high in every low phase while En is
             high, the S_RUN window trip, the cool-downs, the soft-start
             retries and their 28-of-32 window trips, and then the strike
             latch - every gate pulse is the modulator's, whole and exactly
             _E_GATE_LATENCY_CLKS later. The modulator's on-time is below the
             soft-start floor, so no ceiling cuts it in any state. A PWM
             cut while CP_trig is high, while a window trip is asserted or
             while the latch is set loses or shortens gate pulses here. En
             must have been high across faulted cycles, so CP_trig was seen.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    dut.osc_on_clks.value = _E_OSC_UNDER_FLOOR
    await bring_up(dut, model, pgood=False)

    recorder = _ERecorder(dut)
    recorder.start()
    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * 8)
    trip_start_ns = get_sim_time("ns")
    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await wait_ms(dut, model, SETTLE_LATCH_MS)
    await set_knob(dut, model, "overcurrent", 0)
    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * 8)
    osc, pwm = recorder.stop()

    en_falls = [t for t, level in recorder.edges["En"] if not level and t > trip_start_ns]
    assert en_falls, "En never fell under a persistent overcurrent"
    faulted_pulses = [p for p in pwm if trip_start_ns < p[0] < en_falls[0]]
    assert len(faulted_pulses) >= 2, \
        f"only {len(faulted_pulses)} gate pulses between the overcurrent and the first trip"
    _e_expect_gate_follows(osc, pwm, "persistent overcurrent to the latch")

    await check(dut, model)
    assert model.latch_out == 1 and int(dut.latch_out.value) == 1, "the strikes did not latch"
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def gate_pwm_through_host_disable(dut):

    """
    Purpose: AI-written, gap group 2 (PWM_out with a host disable). A keyed
             host disable stops the converter through En alone: before, during
             and after it, and across the host re-enable and the soft start
             that follows, every gate pulse is the modulator's, whole and
             exactly _E_GATE_LATENCY_CLKS later (an on-time below the
             soft-start floor, so no ceiling cuts it). pwm_mask held in reset
             while the host enable is clear, or a modulator input gated by
             the host enable, drops the gate pulses of the disabled stretch.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    dut.osc_on_clks.value = _E_OSC_UNDER_FLOOR
    await bring_up(dut, model, pgood=False)

    recorder = _ERecorder(dut)
    recorder.start()
    await ClockCycles(dut.clk, _E_OSC_PERIOD_CLKS * 8)
    await host_disable(dut, model)
    await wait_ms(dut, model, 0.3)
    assert int(dut.En.value) == 0, "En high after a host disable"
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    osc, pwm = recorder.stop()

    en_edges = [level for _, level in recorder.edges["En"]]
    assert en_edges[:2] == [0, 1], f"En edges {en_edges}: wanted a fall at the disable, a rise at the enable"
    _e_expect_gate_follows(osc, pwm, "host disable and re-enable")

    await check(dut, model)
    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await check_sva(dut, failures_before)


# ==============================================================================
# Gap closure, batch F: groups 1 and 2 of the pmic_top gap decisions (this run)
#
#   Group 1 - "LED pins not checked at pmic_top: the strike blink period,
#             Green_LED in soft start, Red_LED1 blinking during the hiccup and
#             retry, Red_LED1 before the SCR read-back follows latch_out, and
#             pgood_LED against PGOOD outside S_RUN are untested"
#   Group 2 - "the switch press restoring a host-disabled enable is never
#             exercised: no test presses or releases the switch while
#             CONTROL.enable is clear and checks spi_enable and En, collides a
#             press with a host disable, or presses during a fault, a latch,
#             S_SS or S_HICCUP"
#
# Written by the gap-closure agent from the testbench, the supervisor model and
# the designer's gap descriptions; the tests above this block are untouched.
# Stimulus through the harness ports only; helpers and constants of this block
# carry the _f_ / _F_ prefix.
# ==============================================================================

# _F_BLINK_HALF_MS: Red_LED1's strike blink half-period - 125 ms (fault_LED)
_F_BLINK_HALF_MS = 125
# _F_BLINK_TOL_MS: slack on a measured half-period - two clocks
_F_BLINK_TOL_MS = 2 * CLK_PERIOD_NS / 1_000_000
# _F_HICCUP_BASE: a 5 ms hiccup base in clocks (the reset value), so strike 2
#                 cools down for 20 ms - long enough to look at, well inside a
#                 125 ms blink half-period
_F_HICCUP_BASE = 250_000
# _F_SLOW_STEP: cycles per soft-start step for a ramp long enough to look at
#               (the reset value: about 2.5 ms)
_F_SLOW_STEP = DEFAULT_CYCLES_PER_STEP
# _F_CLEAN_RUN_LONG: the reset clean-run window, 1 s of switching cycles - so a
#                    strike outlives two blink half-periods
_F_CLEAN_RUN_LONG = 450_000
# _F_LATCH_SHOW_CLKS: clocks from latch_out rising to Red_LED1 solid - fault_LED
#                     takes latch_out directly, so a registered output at most
_F_LATCH_SHOW_CLKS = 2
# _F_LOOK_STEP_MS: sampling step while watching the LEDs through a cool-down
_F_LOOK_STEP_MS = 0.25
# _F_STATE_HICCUP: STATUS[1:0] in S_HICCUP (supervisor_model S_HICCUP)
_F_STATE_HICCUP = 3
# _F_INSIDE_DEBOUNCE_MS: a time well inside the 20 ms switch debounce
_F_INSIDE_DEBOUNCE_MS = 5
# _F_SETTLE_HOST_MS: time for a host-enable change to be read back and acted on
_F_SETTLE_HOST_MS = 2


async def _f_program_timers(dut, model, hiccup_base=_F_HICCUP_BASE, cycles_per_step=_F_SLOW_STEP,
                            clean_run=_F_CLEAN_RUN_LONG, max_strikes=MAX_STRIKES):

    """
    Purpose: One keyed frame writing the whole bank (S_OFF only, so the
             converter must be off), with the given hiccup base (clocks),
             cycles per ramp step and clean-run window (switching cycles),
             the run/SS thresholds and MAX_ON at their reset values; the model
             takes the same timers.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
    from board import bytes_le

    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, max_strikes, MAX_ON_COUNTS]
            + bytes_le(hiccup_base, 3) + [cycles_per_step] + bytes_le(clean_run, 3))
    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
    model.fast_timers()
    model.hiccup_base_ms  = hiccup_base * CLK_PERIOD_NS / 1_000_000
    model.cycles_per_step = cycles_per_step
    model.clean_run_ms    = clean_run * CYCLE_MS
    model.max_strikes     = max_strikes


async def _f_edge_ns(dut, signal_name, rising, timeout_ms):

    """
    Purpose: edge_within, in whole ns (None if no edge came in time).
    """
    at = await edge_within(dut, signal_name, rising, timeout_ms)
    return None if at is None else round(at * 1_000_000)


def _f_now_ns():
    """Purpose: The current simulation time in whole ns."""
    return round(get_sim_time("ns"))


async def _f_at_falling_edge(dut, t_ns):

    """
    Purpose: Resume on the falling clock edge at simulation time t_ns.
    """
    wait = t_ns - _f_now_ns()
    assert wait >= CLK_PERIOD_NS, f"target time {t_ns} ns is not ahead of now ({_f_now_ns()} ns)"
    await Timer(wait - CLK_PERIOD_NS // 2, units="ns")
    await FallingEdge(dut.clk)
    assert _f_now_ns() == t_ns, f"resumed at {_f_now_ns()} ns, wanted the falling edge at {t_ns} ns"


async def _f_status_bits(dut):

    """
    Purpose: STATUS read over SPI: (state, en_switch, spi_enable).
    """
    status = await read_register(dut, ADDR_STATUS)
    return status & 0x3, (status >> 4) & 1, (status >> 5) & 1


def _f_pgood_led_follows(dut, where):

    """
    Purpose: pgood_LED shows PGOOD, and outside S_RUN both are low.
    """
    pgood, led = int(dut.PGOOD.value), int(dut.pgood_LED.value)
    assert led == pgood, f"{where}: pgood_LED {led} but PGOOD {pgood}"
    assert pgood == 0, f"{where}: PGOOD high outside S_RUN"


@cocotb.test(skip=not TELEMETRY)
async def led_red1_blink_half_period_through_hiccup(dut):

    """
    Purpose: Gap group 1 (strike blink period, Red_LED1 in the hiccup and the
             retry, pgood_LED against PGOOD outside S_RUN). One strike is
             taken with the 1 s clean-run window, so Red_LED1 blinks. At the
             start of a lit half-period a second strike is taken: through its
             20 ms cool-down (STATUS S_HICCUP) and the 2.5 ms soft-start retry
             (STATUS S_SS) Red_LED1 must stay lit - the strikes are still
             outstanding - while pgood_LED follows PGOOD, both dark (and
             Green_LED is dark in the cool-down). The lit half-period must end
             exactly 125 ms after it began. A blink counter sized in switching
             cycles (1.1 ms), or a Red_LED1 that shows strikes only in S_RUN,
             ends it early.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await _f_program_timers(dut, model)
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)

    await trip_once(dut, model)                          # strike 1: Red_LED1 blinks
    await settle(dut, model, 0.5)
    await check(dut, model)

    lit_at = await _f_edge_ns(dut, "Red_LED1", rising=True, timeout_ms=2 * _F_BLINK_HALF_MS)
    assert lit_at is not None, "Red_LED1 never lit with a strike outstanding"
    dark_at = cocotb.start_soon(_f_edge_ns(dut, "Red_LED1", rising=False,
                                           timeout_ms=_F_BLINK_HALF_MS + 1))

    cool_down = await trip_once(dut, model)              # strike 2, at the start of the lit half
    assert cool_down > 0 and model.strikes == 2
    await wait_ms(dut, model, cool_down / 2)
    state, _, _ = await _f_status_bits(dut)
    assert state == _F_STATE_HICCUP, f"STATUS state {state} mid cool-down, wanted S_HICCUP"
    assert int(dut.Red_LED1.value) == 1, "Red_LED1 dark in S_HICCUP with two strikes outstanding"
    assert int(dut.Green_LED.value) == 0, "Green_LED lit in S_HICCUP"
    _f_pgood_led_follows(dut, "S_HICCUP")

    retry_at = await _f_edge_ns(dut, "En", rising=True, timeout_ms=cool_down)
    assert retry_at is not None, "no retry after the cool-down"
    state, _, _ = await _f_status_bits(dut)
    assert state == S_SS, f"STATUS state {state} just after the retry began, wanted S_SS"
    assert int(dut.Red_LED1.value) == 1, "Red_LED1 dark in the soft-start retry with strikes outstanding"
    _f_pgood_led_follows(dut, "S_SS")

    await settle(dut, model, 0.5)
    await check(dut, model)
    assert int(dut.Green_LED.value) == 1

    dark = await dark_at
    assert dark is not None, f"Red_LED1 still lit {_F_BLINK_HALF_MS + 1} ms after it lit"
    half_ms = (dark - lit_at) / 1_000_000
    assert abs(half_ms - _F_BLINK_HALF_MS) <= _F_BLINK_TOL_MS, \
        f"Red_LED1 lit half-period {half_ms:.6f} ms, wanted {_F_BLINK_HALF_MS} ms, unbroken by the hiccup and retry"

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def led_red1_solid_from_cpld_latch_out(dut):

    """
    Purpose: Gap group 1 (Red_LED1 before the SCR read-back follows
             latch_out). A persistent overcurrent runs the strikes out early
             in the first, dark half of the blink, so Red_LED1 is low when the
             strike counter's latch_out rises. Red_LED1 must be solid within
             two clocks of latch_out - fault_LED shows the CPLD's own latch -
             and stay so; the SCR read-back's 1 ms debounce has not finished
             yet. A Red_LED1 fed the debounced read-back stays dark for that
             millisecond. Then pgood_LED and PGOOD are both low.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    rose = cocotb.start_soon(_f_edge_ns(dut, "latch_out", rising=True, timeout_ms=SETTLE_LATCH_MS))
    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    rose_at = await rose
    assert rose_at is not None, "latch_out never rose under a persistent overcurrent"
    red1_at_rise = int(dut.Red_LED1.value)
    dut._log.info(f"latch_out rose at {rose_at} ns with Red_LED1 {red1_at_rise} (dark half of the blink)")
    await ClockCycles(dut.clk, _F_LATCH_SHOW_CLKS)
    assert int(dut.Red_LED1.value) == 1, \
        f"Red_LED1 not solid {_F_LATCH_SHOW_CLKS} clocks after latch_out rose (it was {red1_at_rise} at the rise)"
    went_dark = await edge_within(dut, "Red_LED1", rising=False, timeout_ms=2 * FAULT_ASSERT_MS)
    assert went_dark is None, "Red_LED1 dropped after latch_out rose"

    await set_knob(dut, model, "overcurrent", 0)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    _f_pgood_led_follows(dut, "latched")

    await check_sva(dut, failures_before)


async def _f_press_on_modulator_edge(dut, model):

    """
    Purpose: Close the enable switch on the falling clock edge after a
             modulator rising edge, so two presses see the same modulator
             phase; tell the model. Returns the press time in ns.
    """
    await RisingEdge(dut.Osc_in)
    await FallingEdge(dut.clk)
    pressed_at = _f_now_ns()
    dut.en_from_switch.value = 1
    model.set_switch(1)
    return pressed_at


@cocotb.test(skip=not TELEMETRY)
async def switch_press_restores_host_enable_next_clock(dut):

    """
    Purpose: Gap group 2 (press while CONTROL.enable is clear: spi_enable and
             En). The same switch press, at the same modulator phase, twice:
             first with the host enabled, then after a keyed host disable.
             The second press must re-enable the host enable (STATUS
             spi_enable set, the converter starts) and En must rise exactly
             one clock later than the first time - reg_file restores
             spi_enable on the clock after the debounced rise, and the
             supervisor sees it there. A press pulse registered once more
             starts it two clocks late; a host enable ORed with the press
             pulse at the top starts it with no delay at all.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    pressed_at = await _f_press_on_modulator_edge(dut, model)
    en_at = await _f_edge_ns(dut, "En", rising=True, timeout_ms=SETTLE_START_MS)
    assert en_at is not None, "En did not rise after the switch press"
    latency_enabled = en_at - pressed_at
    await settle(dut, model, 0.5)
    await check(dut, model)

    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await host_disable(dut, model)
    await wait_ms(dut, model, 0.1)
    await check(dut, model)
    _, _, host = await _f_status_bits(dut)
    assert host == 0, "STATUS spi_enable set after the keyed host disable"

    pressed_at = await _f_press_on_modulator_edge(dut, model)
    en_at = await _f_edge_ns(dut, "En", rising=True, timeout_ms=SETTLE_START_MS)
    assert en_at is not None, "a switch press did not restart a host-disabled converter"
    latency_restored = en_at - pressed_at
    dut._log.info(f"press to En: {latency_enabled} ns host enabled, {latency_restored} ns host disabled")
    assert latency_restored - latency_enabled == CLK_PERIOD_NS, \
        f"En rose {(latency_restored - latency_enabled) // CLK_PERIOD_NS} clocks later after a press that " \
        f"restored the host enable than after a plain press, wanted 1"
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.host_enable == 1

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def switch_press_restore_waits_for_debounce(dut):

    """
    Purpose: Gap group 2 (press and release while CONTROL.enable is clear).
             With the host disabled: closing the switch re-enables the host
             enable only at the debounced rise - 5 ms after the switch closed
             STATUS still shows spi_enable and en_switch clear and En low;
             after the debounce both are set and the converter starts. A
             release does not restore it either: the host is disabled again,
             the switch opened (spi_enable stays clear), and a 5 ms bounce of
             the switch - shorter than the debounce - leaves it clear. A press
             detector that compares the delayed debounced switch with the
             undebounced one restores the host enable at the raw edge.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)
    await host_disable(dut, model)
    await wait_ms(dut, model, 0.1)
    await check(dut, model)

    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, _F_INSIDE_DEBOUNCE_MS)
    _, switch_seen, host = await _f_status_bits(dut)
    assert switch_seen == 0, "STATUS en_switch set inside the switch debounce"
    assert host == 0, f"STATUS spi_enable restored {_F_INSIDE_DEBOUNCE_MS} ms into the switch debounce"
    assert int(dut.En.value) == 0, "En high before the switch press debounced"
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)
    assert model.host_enable == 1 and model.state() == S_RUN

    await host_disable(dut, model)
    await wait_ms(dut, model, 0.1)
    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    _, _, host = await _f_status_bits(dut)
    assert host == 0, "STATUS spi_enable restored by opening the switch"

    await glitch_knob(dut, "en_from_switch", 1, ms_clocks(_F_INSIDE_DEBOUNCE_MS))
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    _, _, host = await _f_status_bits(dut)
    assert host == 0, f"STATUS spi_enable restored by a {_F_INSIDE_DEBOUNCE_MS} ms switch bounce"

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def switch_press_restores_host_enable_while_faulted(dut):

    """
    Purpose: Gap group 2 (press during a fault and a latch). The switch press
             re-enables a host-disabled converter whatever else holds it off:
             pressed with the host disabled and a live (debounced) OTP, then
             with a live UVLO, then with the SCR latched by the analog OVP,
             STATUS spi_enable must read set after the press; when the fault
             clears the converter starts with no host command. A press that
             is ignored while a fault or the latch read-back is live leaves
             spi_enable clear.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    for knob in ["OTP_trig", "UVLO_trig"]:
        dut._log.info(f"press with {knob} live and the host disabled")
        await host_disable(dut, model)
        await wait_ms(dut, model, 0.1)
        await set_knob(dut, model, knob, 1)
        await wait_ms(dut, model, SETTLE_FAULT_MS)
        await check(dut, model)
        await set_knob(dut, model, "en_from_switch", 1)
        await wait_ms(dut, model, SETTLE_START_MS)
        await check(dut, model)
        _, _, host = await _f_status_bits(dut)
        assert host == 1, f"switch press with {knob} live left STATUS spi_enable clear"
        assert int(dut.En.value) == 0, f"En high with {knob} live"
        await set_knob(dut, model, knob, 0)
        await settle(dut, model, SETTLE_FAULT_MS)
        await check(dut, model)
        assert model.state() == S_RUN
        await set_knob(dut, model, "en_from_switch", 0)
        await wait_ms(dut, model, SETTLE_START_MS)
        await check(dut, model)

    dut._log.info("press with the SCR latched and the host disabled")
    await pulse_knob(dut, "ovp_trip", 10)
    model.ovp_trip()
    await host_disable(dut, model)
    await wait_ms(dut, model, SETTLE_FAULT_MS)
    await check(dut, model)
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)
    _, _, host = await _f_status_bits(dut)
    assert host == 1, "switch press with the SCR latched left STATUS spi_enable clear"
    assert int(dut.En.value) == 0 and int(dut.Red_LED1.value) == 1

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def switch_press_collides_with_host_disable(dut):

    """
    Purpose: Gap group 2 (a press colliding with a host disable). reg_file
             applies the switch press last, so a keyed host disable that
             commits on the very clock reg_file takes the press (the clock
             after the debounced switch rise) loses: spi_enable stays set and
             the converter starts. Calibration, with the converter running:
             the clocks from the start of a host-disable frame to En falling
             (spi_enable's commit), and from opening the switch to En falling
             (the debounced edge - the switch debounce is the same for both
             edges). Then three presses with the host enabled, each with a
             host disable timed to commit one clock after, on, and one clock
             before the press clock: spi_enable must end clear, set, set. A
             press pulse that is suppressed while the host enable is still
             set loses the collision.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_DISABLE_KEY, DISABLE_KEY, ADDR_CONTROL

    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await FallingEdge(dut.clk)
    frame_at = _f_now_ns()
    fell = cocotb.start_soon(_f_edge_ns(dut, "En", rising=False, timeout_ms=1))
    await host_disable(dut, model)
    fell_at = await fell
    assert fell_at is not None, "En did not fall on the keyed host disable"
    commit_ns = fell_at - frame_at
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)

    fell = cocotb.start_soon(_f_edge_ns(dut, "En", rising=False, timeout_ms=SETTLE_START_MS))
    await FallingEdge(dut.clk)
    opened_at = _f_now_ns()
    dut.en_from_switch.value = 0
    model.set_switch(0)
    fell_at = await fell
    assert fell_at is not None, "En did not fall after the switch opened"
    debounce_ns = fell_at - opened_at
    dut._log.info(f"host disable commits {commit_ns} ns after the frame starts; "
                  f"switch edge seen {debounce_ns} ns after the pin")
    await wait_ms(dut, model, SETTLE_START_MS)
    await check(dut, model)

    for offset in (-1, 0, 1):
        # offset: clocks from the host disable's commit to the clock on which
        # reg_file takes the press - the clock after the debounced switch rise
        await FallingEdge(dut.clk)
        pressed_at = _f_now_ns()
        dut.en_from_switch.value = 1
        await _f_at_falling_edge(dut, pressed_at + debounce_ns + CLK_PERIOD_NS - commit_ns
                                 - offset * CLK_PERIOD_NS)
        await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
        await Timer(_F_SETTLE_HOST_MS * 1_000_000, units="ns")
        _, switch_seen, host = await _f_status_bits(dut)
        wanted = int(offset >= 0)
        assert switch_seen == 1, "STATUS en_switch clear after the press debounced"
        assert host == wanted, \
            f"press reached reg_file {offset} clock(s) after the host disable committed: STATUS spi_enable {host}, " \
            f"wanted {wanted} ({'the press wins' if wanted else 'the later disable wins'})"
        assert int(dut.En.value) == wanted, f"En {int(dut.En.value)} with spi_enable {host}"
        # back to switch open, host enabled
        await FallingEdge(dut.clk)
        dut.en_from_switch.value = 0
        await Timer(SETTLE_START_MS * 1_000_000, units="ns")
        await spi_write(dut, ADDR_CONTROL, [0x01])
        await ClockCycles(dut.clk, 100)
        assert int(dut.En.value) == 0

    await check_sva(dut, failures_before)


# Groups 1 and 2 of the pmic_top gap decisions (batch G) follow: the supervisor
# handshakes to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the
# window trip), soft-start overcurrent on a retry ramp and at the end of the
# ramp, and the overcurrent window near its sampling instant (blanking,
# sampling edge, synchroniser), with thresholds above the default or trip_ss
# below trip_run, and FCOUNT_SS after the ramp. Every stimulus goes through the
# harness's ports: the overcurrent knob, timed to the clock against the
# modulator's own edges, and osc_on_clks, which shapes the modulator.

# _G_BLANK_CLKS: fault_arbiter's valley-sample lookback - the CP level this many
#                clocks before the first clock edge that sees the modulator high
#                is the cycle's sample (the module's 5-clock, 100 ns default)
_G_BLANK_CLKS = 5
# _G_OFF_SAMPLE_CLKS: CP pulse positions that must NOT be the sample: one and two
#                     clocks either side of the lookback
_G_OFF_SAMPLE_CLKS = [_G_BLANK_CLKS - 2, _G_BLANK_CLKS - 1, _G_BLANK_CLKS + 1, _G_BLANK_CLKS + 2]
# _G_OSC_HIGH: an osc_on_clks above the period - the modulator held high
_G_OSC_HIGH = 255
# _G_TRIP_RUN_RAISED: a RUN trip threshold above the 12-of-16 default
_G_TRIP_RUN_RAISED = TRIP_RUN_DEFAULT + 2
# _G_TRIP_SS_LOW: a soft-start trip threshold below the RUN threshold in force
_G_TRIP_SS_LOW = 12
# _G_SS_FAULTS_AT_END: faulted samples in the last ramp cycles of the FCOUNT_SS check
_G_SS_FAULTS_AT_END = 10
# _G_FCOUNT_SS_DEFAULT: FCOUNT_SS, the soft-start window count frozen at the end
#                       of the ramp, if host_if_constants names no address for it
_G_FCOUNT_SS_DEFAULT = 0x16


def _g_ramp_width(cycle):

    """
    Purpose: Gate pulse width, in clocks, of soft-start cycle `cycle` (1 = the
             first after En rises) with the modulator above the ceiling: the
             ceiling starts one step above MIN_ON and steps once per cycle with
             the fast timers, and the gate is cut at ceiling + 1. The last
             ramp cycle is the one cut at MAX_ON clocks.
    """
    return MIN_ON_COUNTS + 1 + cycle


async def _g_pulse_before_turn_on(dut, clocks_before):

    """
    Purpose: Called on a modulator rising edge: one clock of overcurrent, seen
             by the clock edge `clocks_before` clocks before the first edge that
             sees the modulator's next turn-on. Returns at that turn-on, with
             its simulation time in ns.
    """
    from top_constants import OSC_PERIOD_CLKS
    await ClockCycles(dut.clk, OSC_PERIOD_CLKS - clocks_before)
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    await RisingEdge(dut.Osc_in)
    return get_sim_time("ns")


async def _g_sample_pulses(dut, clocks_before, cycles):

    """
    Purpose: From the next modulator turn-on, one-clock overcurrent pulses at
             `clocks_before` before each of the following `cycles` turn-ons,
             until En falls. Returns (n, latency): the number of pulses placed
             before the trip - the sample that completed the window - and En's
             fall in clocks after that sample's turn-on; (None, None) if En
             never fell.
    """
    await RisingEdge(dut.Osc_in)
    fall = []

    async def watch():
        await FallingEdge(dut.En)
        fall.append(get_sim_time("ns"))

    watcher = cocotb.start_soon(watch())
    rises = []
    for _ in range(cycles):
        rises.append(await _g_pulse_before_turn_on(dut, clocks_before))
        if fall:
            break
    if not fall:
        await ClockCycles(dut.clk, 10)
    watcher.kill()
    if not fall:
        return None, None
    n = len([t for t in rises if t <= fall[0]])
    return n, round((fall[0] - rises[n - 1]) / CLK_PERIOD_NS)


async def _g_restart_ramp(dut, model):

    """
    Purpose: A fresh soft start with no strike: host disable, then enable.
    """
    await host_disable(dut, model)
    await wait_ms(dut, model, 0.1)
    await host_enable(dut, model)


async def _g_wait_ramp_pulse(dut, width):

    """
    Purpose: Wait for the end of the next gate pulse exactly `width` clocks
             wide; False if the gate stops pulsing first.
    """
    for _ in range(4 * MAX_ON_COUNTS):
        if await edge_within(dut, "PWM_out", rising=True, timeout_ms=2 * CYCLE_MS) is None:
            return False
        rise_ns = get_sim_time("ns")
        await FallingEdge(dut.PWM_out)
        if round((get_sim_time("ns") - rise_ns) / CLK_PERIOD_NS) == width:
            return True
    return False


async def _g_count_turn_ons(counter):

    """
    Purpose: Count modulator turn-ons into counter[0] until killed.
    """
    while True:
        await RisingEdge(counter[1].Osc_in)
        counter[0] += 1


def _g_fcount_ss_address():

    """
    Purpose: The FCOUNT_SS register address: host_if_constants' name for it,
             else 0x16.
    """
    address = counter_address("ADDR_FCOUNT_SS", "ADDR_FCOUNT", "ADDR_SS_FCOUNT")
    return _G_FCOUNT_SS_DEFAULT if address is None else address


@cocotb.test(skip=not TELEMETRY)
async def g_window_sample_instant_and_trip_latency(dut):

    """
    Purpose: Gap groups 2 (CP pulses near the sampling instant: blanking,
             sampling edge, synchroniser) and 1 (S_RUN to S_HICCUP on the window
             trip, to the clock; a soft-start trip on a retry ramp). Each
             faulted cycle is a single clock of overcurrent, so only an arbiter
             that samples exactly there counts it:
               - in S_RUN, pulses 3, 4, 6 and 7 clocks before the modulator's
                 turn-on never trip; at 5 clocks (BLANK_CLKS) the 12th pulse
                 trips. A 7-clock lookback, a cycle boundary taken one clock
                 late from the gate PWM, or the raw CP pin in place of its
                 synchronised copy all sample elsewhere and never trip;
               - the retry ramp after that strike is tripped the same way by
                 its 28th pulse (TRIP_SS), and En falls the same number of
                 clocks after the completing sample in both windows. A RUN
                 trip retimed through a flop before the supervisor lands one
                 clock later than the soft-start one.
             The bound checkers and check() see the rest.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    for clocks_before in _G_OFF_SAMPLE_CLKS:
        n, _ = await _g_sample_pulses(dut, clocks_before, WINDOW_RUN + 2)
        assert n is None, \
            f"one-clock CP pulses {clocks_before} clocks before the turn-on tripped the run window " \
            f"after {n}: the sample is {_G_BLANK_CLKS} clocks before it"
    await check(dut, model)
    assert model.strikes == 0

    n, run_latency = await _g_sample_pulses(dut, _G_BLANK_CLKS, WINDOW_RUN + 2)
    assert n == TRIP_RUN_DEFAULT, \
        f"CP pulses at the {_G_BLANK_CLKS}-clock sample instant tripped S_RUN after {n}, wanted {TRIP_RUN_DEFAULT}"
    model.overcurrent_trip()

    retry = await edge_within(dut, "En", rising=True, timeout_ms=3 * FAST_HICCUP_MS)
    assert retry is not None, "no retry ramp after the first strike"
    n, ss_latency = await _g_sample_pulses(dut, _G_BLANK_CLKS, TRIP_SS_DEFAULT + 4)
    assert n == TRIP_SS_DEFAULT, \
        f"CP pulses on the retry ramp tripped S_SS after {n}, wanted {TRIP_SS_DEFAULT}"
    model.overcurrent_trip()
    assert run_latency == ss_latency, \
        f"En fell {run_latency} clocks after the run window's completing sample, " \
        f"{ss_latency} after the soft-start window's: the two exits are not on the same clock"

    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 2
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def g_window_thresholds_raised_run_and_low_ss(dut):

    """
    Purpose: Gap group 2 (trip thresholds above the default, trip_ss below
             trip_run). Live TRIP_RUN raised to 14: 13 faulted cycles of every
             16 run on for 2 ms without a trip, 14 trip - a RUN threshold
             capped at the 12 default trips on the 13. Then TRIP_RUN at 16 and
             TRIP_SS at 12, below it: a soft start with 10 of every 32 cycles
             faulted ramps through, one with 12 of 32 trips - a soft-start
             threshold floored at the RUN threshold (16) lets it through.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await write_live_thresholds(dut, trip_run=_G_TRIP_RUN_RAISED)
    dut.oc_per16.value = _G_TRIP_RUN_RAISED - 1
    await wait_ms(dut, model, 2)
    dut.oc_per16.value = 0
    await check(dut, model)
    assert model.strikes == 0, "model out of step"

    dut.oc_per16.value = _G_TRIP_RUN_RAISED
    model.overcurrent_trip()
    await ClockCycles(dut.clk, ms_clocks(0.1))
    dut.oc_per16.value = 0
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 1

    await write_live_thresholds(dut, trip_run=WINDOW_RUN, trip_ss=_G_TRIP_SS_LOW)
    for per16 in [_G_TRIP_SS_LOW // 2 - 1, _G_TRIP_SS_LOW // 2]:
        dut._log.info(f"soft start with {per16} of every 16 cycles faulted, TRIP_SS {_G_TRIP_SS_LOW}")
        await host_disable(dut, model)
        await wait_ms(dut, model, 0.1)
        dut.oc_per16.value = per16
        await host_enable(dut, model)
        if 2 * per16 >= _G_TRIP_SS_LOW:
            model.overcurrent_trip()
        await ClockCycles(dut.clk, ms_clocks(0.12))
        dut.oc_per16.value = 0
        await settle(dut, model, 0.5)
        await check(dut, model)
    assert model.strikes == 2

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def g_ramp_end_handover_to_the_clock(dut):

    """
    Purpose: Gap group 1 (S_SS to S_RUN on SS_done, to the clock; soft-start
             overcurrent on a retry ramp, at the end of the ramp, with CP high
             at the end of the ramp). The modulator runs above the ceiling, so
             each ramp cycle's gate width tells which cycle it is, and the
             ramp completes as the last cycle (cut at MAX_ON) turns off.
               1. 28 faulted samples ending with the last ramp cycle's sample:
                  the soft-start window trips in that cycle - one strike.
               2. On the retry ramp, 27 faulted samples up to the last ramp
                  cycle; the modulator then stays off for one clock only and
                  turns on again, with CP still high. That turn-on's sample is
                  counted on the last S_SS clock - FCOUNT_SS reads 28 - but
                  the soft-start trip it completes reaches the supervisor one
                  clock after SS_done, when it has already entered S_RUN: no
                  hiccup. A supervisor that sees SS_done a clock late, or
                  that holds S_SS while the valley comparator is high, is
                  still in S_SS when that trip arrives and hiccups. The run
                  window then starts empty: 12 faulted samples trip it.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
    await ClockCycles(dut.clk, 300)

    last_cycle = MAX_ON_COUNTS - MIN_ON_COUNTS - 1
    await _g_restart_ramp(dut, model)
    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle - TRIP_SS_DEFAULT)), \
        "ramp pulse widths not as the fast ramp steps them"
    counter = [0, dut]
    count_task = cocotb.start_soon(_g_count_turn_ons(counter))
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    model.overcurrent_trip()
    fell = await edge_within(dut, "En", rising=False, timeout_ms=(TRIP_SS_DEFAULT + 4) * CYCLE_MS)
    count_task.kill()
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    assert fell is not None, "28 faulted samples ending on the last ramp cycle did not trip the soft-start window"
    assert counter[0] == TRIP_SS_DEFAULT, \
        f"soft-start trip after {counter[0]} faulted samples, wanted {TRIP_SS_DEFAULT} (the last ramp cycle's)"

    assert await edge_within(dut, "En", rising=True, timeout_ms=3 * FAST_HICCUP_MS) is not None, \
        "no retry ramp after the strike"
    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle - TRIP_SS_DEFAULT + 1)), \
        "retry ramp pulse widths not as the fast ramp steps them"
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle)), \
        "the retry ramp stopped before its last cycle with 27 faulted samples"
    await FallingEdge(dut.Osc_in)                         # the last ramp cycle turns off
    await RisingEdge(dut.clk)                             # one clock sees it off
    await FallingEdge(dut.clk)
    dut.osc_on_clks.value = _G_OSC_HIGH                   # and on again
    await ClockCycles(dut.clk, 20)
    await FallingEdge(dut.clk)
    dut.osc_on_clks.value = OSC_ON_ABOVE_CEILING
    dut.overcurrent.value = 0
    assert int(dut.En.value) == 1, \
        "the sample taken one clock after the ramp completed tripped the soft-start window"

    fcount = await read_register(dut, _g_fcount_ss_address())
    assert fcount == TRIP_SS_DEFAULT, \
        f"FCOUNT_SS {fcount} after the ramp: the turn-on one clock after the ramp's last " \
        f"cycle should be the soft-start window's {TRIP_SS_DEFAULT}th faulted sample"

    n, _ = await _g_sample_pulses(dut, _G_BLANK_CLKS, WINDOW_RUN)
    assert n == TRIP_RUN_DEFAULT, \
        f"run window tripped after {n} faulted samples in S_RUN, wanted {TRIP_RUN_DEFAULT}"
    model.overcurrent_trip()

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 2
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def g_first_run_sample_and_fcount_ss_after_ramp(dut):

    """
    Purpose: Gap groups 2 (FCOUNT_SS after the ramp; the window scope on the
             last S_SS clock) and 1 (CP high at the end of the ramp). The
             modulator leaves 3 clocks of low phase (108 of 111), so the
             sample of the first cycle after the ramp looks back into the
             last ramp cycle, across the S_SS to S_RUN handover.
               1. Faults on the last 10 ramp samples only: in S_RUN FCOUNT_SS
                  reads 10, the frozen soft-start count. An arbiter that
                  clears its windows on the last S_SS clock reads 0.
               2. Faults from the first sample after the ramp on: the run
                  window trips on exactly the 12th. An arbiter that clears its
                  CP history on the last S_SS clock loses the first sample,
                  and a supervisor that holds S_SS while CP is high gives it
                  to the soft-start window; either trips a sample late.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    dut.osc_on_clks.value = OSC_ON_NEAR_FULL
    await ClockCycles(dut.clk, 300)
    last_cycle = MAX_ON_COUNTS - MIN_ON_COUNTS - 1

    await _g_restart_ramp(dut, model)
    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle - _G_SS_FAULTS_AT_END)), \
        "ramp pulse widths not as the fast ramp steps them"
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle)), "the ramp stopped before its last cycle"
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    await settle(dut, model, 0.2)
    await check(dut, model)
    fcount = await read_register(dut, _g_fcount_ss_address())
    assert fcount == _G_SS_FAULTS_AT_END, \
        f"FCOUNT_SS {fcount} after a ramp whose last {_G_SS_FAULTS_AT_END} samples were faulted"

    await _g_restart_ramp(dut, model)
    assert await _g_wait_ramp_pulse(dut, _g_ramp_width(last_cycle)), "the ramp stopped before its last cycle"
    counter = [0, dut]
    count_task = cocotb.start_soon(_g_count_turn_ons(counter))
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    model.overcurrent_trip()
    fell = await edge_within(dut, "En", rising=False, timeout_ms=(WINDOW_RUN + 4) * CYCLE_MS)
    count_task.kill()
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    assert fell is not None, "a persistent overcurrent from the end of the ramp never tripped the run window"
    assert counter[0] == TRIP_RUN_DEFAULT, \
        f"run window tripped on the {counter[0]}th sample after the ramp, wanted the {TRIP_RUN_DEFAULT}th"

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 1
    await check_sva(dut, failures_before)


# _G_SLOW_CYCLES_PER_STEP: ramp cycles per step for the MAX_ON-ended ramps - slow
#                          enough that the ramp is still running when the write lands
_G_SLOW_CYCLES_PER_STEP = 8
# _G_RAMP_LEAD_CYCLES: ramp cycles run before the reference turn-on (ceiling ~27)
_G_RAMP_LEAD_CYCLES = 120
# _G_MAX_ON_LOW: a live MAX_ON below the ceiling the ramp has reached: the ramp
#                ends as the write lands
_G_MAX_ON_LOW = 20
# _G_COARSE_FAULTS: samples, counted from the reference turn-on, faulted in the
#                   probe that finds which sample the handover falls after
_G_COARSE_FAULTS = range(24, 44)
# _G_WRITE_LEAD_CYCLES: whole modulator periods between the reference turn-on and
#                       the MAX_ON write, so 28 samples fit before the handover
_G_WRITE_LEAD_CYCLES = 10


async def _g_write_slow_ramp_bank(dut, cycles_per_step):

    """
    Purpose: One keyed frame writing the bank with the S_OFF-only cycles per
             ramp step set - everything else as configure_fast_timers has it.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
    from board import bytes_le
    from top_constants import FAST_HICCUP_BASE, FAST_CLEAN_RUN

    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
            + bytes_le(FAST_HICCUP_BASE, 3) + [cycles_per_step] + bytes_le(FAST_CLEAN_RUN, 3))
    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)


async def _g_faults_from(dut, faulted, last):

    """
    Purpose: Called on a modulator turn-on (sample 0): for samples 1 to last,
             one clock of overcurrent at the sample instant of each one in
             `faulted`.
    """
    for sample in range(1, last + 1):
        if sample in faulted:
            await _g_pulse_before_turn_on(dut, _G_BLANK_CLKS)
        else:
            await RisingEdge(dut.Osc_in)


async def _g_ramp_ended_by_write(dut, model, start_clks, faulted):

    """
    Purpose: One slow ramp ended by a live MAX_ON write: restart the ramp with
             MAX_ON at its default, let it run, and on a modulator turn-on (the
             reference, sample 0) fault the samples in `faulted` while the
             MAX_ON write starts _G_WRITE_LEAD_CYCLES periods and `start_clks`
             clocks after the reference.
             Returns (FCOUNT_SS read afterwards, whether En fell).
    """
    await host_disable(dut, model)
    await write_live_thresholds(dut)
    await RisingEdge(dut.Osc_in)
    await FallingEdge(dut.clk)
    await host_enable(dut, model)
    await ClockCycles(dut.clk, _G_RAMP_LEAD_CYCLES * 111)
    await RisingEdge(dut.Osc_in)
    reference = get_sim_time("ns")
    fell = []

    async def watch():
        await FallingEdge(dut.En)
        fell.append(get_sim_time("ns"))

    watcher = cocotb.start_soon(watch())
    faults = cocotb.start_soon(_g_faults_from(dut, set(faulted), max(_G_COARSE_FAULTS) + 2))
    from top_constants import OSC_PERIOD_CLKS
    start_ns = reference + (_G_WRITE_LEAD_CYCLES * OSC_PERIOD_CLKS + start_clks + 1) * CLK_PERIOD_NS
    await Timer(int(start_ns - CLK_PERIOD_NS // 2 - get_sim_time("ns")), units="ns")
    await write_live_thresholds(dut, max_on=_G_MAX_ON_LOW)
    await faults
    watcher.kill()
    fcount = await read_register(dut, _g_fcount_ss_address())
    return fcount, bool(fell)


async def _g_handover_offset(dut, model):

    """
    Purpose: Find, by FCOUNT_SS, the MAX_ON write start (clocks past the
             reference turn-on and the lead periods) at which the ramp's end is just late enough for
             a given sample to be counted in S_SS. Returns (sample, offset):
             with the write started at `offset` that sample is the last the
             soft-start window counts, one clock earlier it is not.
    """
    fcount, fell = await _g_ramp_ended_by_write(dut, model, 111, _G_COARSE_FAULTS)
    assert not fell, "the coarse probe tripped"
    assert 0 < fcount < len(_G_COARSE_FAULTS), \
        f"FCOUNT_SS {fcount}: the MAX_ON write did not end the ramp inside the faulted samples"
    sample = min(_G_COARSE_FAULTS) + fcount - 1
    low, high = 0, 111
    while high - low > 1:
        middle = (low + high) // 2
        fcount, fell = await _g_ramp_ended_by_write(dut, model, middle, {sample})
        assert not fell, "a single faulted sample tripped"
        if fcount:
            high = middle
        else:
            low = middle
    fcount, _ = await _g_ramp_ended_by_write(dut, model, low, {sample})
    assert fcount == 0, f"FCOUNT_SS {fcount} with the write at {low}: the handover is not monotonic in it"
    return sample, high


@cocotb.test(skip=not TELEMETRY)
async def g_ramp_ended_by_max_on_on_the_trip_clock(dut):

    """
    Purpose: Gap group 1 (soft-start overcurrent on the clock the ramp
             completes). A live MAX_ON write below the ceiling ends a running
             ramp when it lands, at any clock, so the ramp's end can be put on
             the clock the soft-start window trips. With the ramp slowed:
               1. FCOUNT_SS, read in S_RUN, finds the write start at which one
                  sample is the last the soft-start window counts (one clock
                  earlier it is not counted): the ramp then completes on the
                  clock after that sample is counted.
               2. With 28 faulted samples ending at it and that write start,
                  the trip reaches the supervisor the clock after S_RUN was
                  entered: no hiccup, FCOUNT_SS 28.
               3. With the write one clock later, SS_done and the trip reach
                  the supervisor on the same clock: the trip wins, a hiccup and
                  a strike. A supervisor that masks the soft-start trip with
                  SS_done hands over to S_RUN instead; one whose soft-start
                  scope ends at SS_done loses the trip.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)
    await host_disable(dut, model)
    await _g_write_slow_ramp_bank(dut, _G_SLOW_CYCLES_PER_STEP)

    sample, offset = await _g_handover_offset(dut, model)
    dut._log.info(f"sample {sample} is the last counted in S_SS with the MAX_ON write {offset} clocks on")
    window = set(range(sample - TRIP_SS_DEFAULT + 1, sample + 1))

    fcount, fell = await _g_ramp_ended_by_write(dut, model, offset, window)
    assert not fell, "the trip completed by the last S_SS sample, a clock after SS_done, caused a hiccup"
    assert fcount == TRIP_SS_DEFAULT, f"FCOUNT_SS {fcount}, wanted {TRIP_SS_DEFAULT}"

    fcount, fell = await _g_ramp_ended_by_write(dut, model, offset + 1, window)
    assert fell, "a soft-start trip on the clock the ramp completed handed over to S_RUN instead of hiccuping"
    model.overcurrent_trip()

    await settle(dut, model, 1)
    await check(dut, model)
    assert model.strikes == 1
    await host_disable(dut, model)
    await configure_fast_timers(dut, model)
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    await check_sva(dut, failures_before)


# ==============================================================================
# Batch H - gap closure: the hiccup cool-down, timed to the clock
#
# Gap group 3 (designer's words): "hiccup cool-down length is checked only
# within a range: needs a clock-exact cool-down at each strike level, a
# host-written base above 5 ms (up to 20 ms) at the top strike level, and an
# overcurrent in the retry soft start". The tests below time each cool-down
# from En's fall at the trip to En's rise at the retry, in clocks, with the
# overcurrent held so every retry trips again in its soft start.
#
# Not closed here (see the run's answer): gap group 1, "lines in the
# g_no_telemetry branch are elaborated only in the SPI-less build
# (TELEMETRY_EN=0)", and gap group 2, "MISO driven z outside S_READ shows only
# in a 4-state simulator" - neither is reachable from the TELEMETRY_EN=1
# Verilator run these tests belong to.
# ==============================================================================

# _H_RETRY_LATENCY_CLKS: clocks En stays low beyond the cool-down itself - the
#                        fixed path from the trip to the S_HICCUP entry, and
#                        from the cool-down's end to S_SS driving En again.
#                        The same at every strike level and every base:
#                        2 clocks, pinned from the unmodified design's run (the
#                        same at strike 1 and 2, as the claim requires).
_H_RETRY_LATENCY_CLKS = 2
# _H_ODD_BASE: a host hiccup base that is not a whole number of ms and is odd,
#              so an off-by-one in the base shows at once (about 1.2 ms)
_H_ODD_BASE = 60_001
# _H_MAX_BASE: the largest legal host hiccup base - 20 ms of clocks
_H_MAX_BASE = 1_000_000


def _h_clocks_now():

    """
    Purpose: Simulation time as a whole number of supervisor clocks.
    """
    return round(get_sim_time("ns") / CLK_PERIOD_NS)


async def _h_write_hiccup_base(dut, model, hiccup_base):

    """
    Purpose: In S_OFF, one keyed frame writing the whole bank with the fast
             timers but the hiccup base set to hiccup_base, read back, and the
             model told. The base is S_OFF-only, so the caller stops the
             converter first.
    """
    from spi_driver import spi_write
    from host_if_constants import ADDR_WRITE_KEY, WRITE_KEY
    from board import bytes_le
    from top_constants import FAST_CYCLES_PER_STEP, FAST_CLEAN_RUN

    bank = ([TRIP_RUN_DEFAULT, TRIP_SS_DEFAULT, MAX_STRIKES, MAX_ON_COUNTS]
            + bytes_le(hiccup_base, 3) + [FAST_CYCLES_PER_STEP] + bytes_le(FAST_CLEAN_RUN, 3))
    await spi_write(dut, ADDR_WRITE_KEY, [WRITE_KEY] + bank)
    readback = await read_register(dut, ADDR_HICCUP, 3)
    assert readback == hiccup_base, f"HICCUP read back {readback}, wrote {hiccup_base}"
    model.fast_timers()
    model.hiccup_base_ms = hiccup_base * CLK_PERIOD_NS / 1_000_000


async def _h_cool_down_clocks(dut, trip_clk, timeout_ms):

    """
    Purpose: Wait for the retry (En rising) after a trip at trip_clk; the
             clocks En stayed low, or None if no retry came in time.
    """
    retry = await edge_within(dut, "En", rising=True, timeout_ms=timeout_ms)
    if retry is None:
        return None
    return _h_clocks_now() - trip_clk


async def _h_next_trip_clock(dut, why):

    """
    Purpose: Wait for En to fall (a trip) within 1 ms; its time in clocks.
    """
    trip = await edge_within(dut, "En", rising=False, timeout_ms=1)
    assert trip is not None, f"no trip within 1 ms: {why}"
    return _h_clocks_now()


async def _h_persistent_cool_downs(dut, base_clks, levels):

    """
    Purpose: With the converter in S_RUN, hold the overcurrent and time each
             cool-down: the first trip from S_RUN, then for every strike level
             in levels the clocks En stays low, and the retry soft start
             tripping again. Returns {level: clocks low}.
    """
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    trip_clk = await _h_next_trip_clock(dut, "first trip from S_RUN")
    measured = {}
    for level in levels:
        wanted_ms = base_clks * (1 << level) * CLK_PERIOD_NS / 1_000_000
        low = await _h_cool_down_clocks(dut, trip_clk, 2 * wanted_ms + 1)
        assert low is not None, f"no retry after strike {level} (base {base_clks} clocks)"
        measured[level] = low
        dut._log.info(f"base {base_clks}: cool-down at strike {level} kept En low {low} clocks")
        trip_clk = await _h_next_trip_clock(dut, f"retry soft start after strike {level} held overcurrent")
    return measured


def _h_check_exact(measured, base_clks):

    """
    Purpose: Every cool-down is base << level clocks plus the same fixed
             retry latency - to the clock.
    """
    for level, low in measured.items():
        wanted = (base_clks << level) + _H_RETRY_LATENCY_CLKS
        assert low == wanted, \
            (f"strike {level}, base {base_clks}: En low {low} clocks, wanted "
             f"{base_clks} << {level} + {_H_RETRY_LATENCY_CLKS} = {wanted} ({low - wanted:+d})")


@cocotb.test(skip=not TELEMETRY)
async def hiccup_cool_down_exact_each_level(dut):

    """
    Purpose: Batch H, gap group 3 (the clock-exact cool-down). A persistent
             overcurrent from S_RUN: each cool-down - from En's fall at the
             trip to its rise at the retry - is the hiccup base shifted by the
             strike level, plus the fixed retry latency, to the clock, at
             strike 1 and strike 2; each retry trips again in its soft start,
             and the third entry latches. Done with the fast 1 ms base, then
             again after a reset with an odd host base (60 001 clocks). A base
             handed to hiccup_timer one clock short or long moves each
             cool-down by 2**level clocks; a cool-down end acted on a clock
             late moves every one by one clock. Seen by the exact compare.
    """
    from top_constants import FAST_HICCUP_BASE

    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    measured = await _h_persistent_cool_downs(dut, FAST_HICCUP_BASE, [1, 2])
    _h_check_exact(measured, FAST_HICCUP_BASE)
    assert await edge_within(dut, "En", rising=True, timeout_ms=10) is None, "En returned after the latch"
    model.persistent_overcurrent()
    await set_knob(dut, model, "overcurrent", 0)
    await check(dut, model)
    assert model.latch_out == 1

    # the same with an odd host base: switch off, reset (drains the latch),
    # program the base in S_OFF, switch on
    await set_knob(dut, model, "en_from_switch", 0)
    await press_reset_button(dut, model)
    await _h_write_hiccup_base(dut, model, _H_ODD_BASE)
    await set_knob(dut, model, "en_from_switch", 1)
    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)
    assert model.state() == S_RUN

    measured = await _h_persistent_cool_downs(dut, _H_ODD_BASE, [1, 2])
    _h_check_exact(measured, _H_ODD_BASE)
    assert await edge_within(dut, "En", rising=True, timeout_ms=10) is None, "En returned after the latch"
    model.persistent_overcurrent()
    await set_knob(dut, model, "overcurrent", 0)
    await check(dut, model)
    assert model.latch_out == 1

    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def hiccup_cool_down_max_base_top_level(dut):

    """
    Purpose: Batch H, gap group 3 (a host base above 5 ms at the top strike
             level). One trip on the fast base takes strike 1; the host then
             stops the converter, writes the largest legal hiccup base (20 ms,
             1 000 000 clocks) and restarts it. A second trip takes strike 2,
             the top level that still retries: the cool-down must be
             4 000 000 clocks plus the fixed retry latency (80 ms), to the
             clock, and the converter returns to S_RUN with two strikes. A base
             capped at the 5 ms default gives 20 ms; a cool-down counter
             sized from the 5 ms default cannot count to 4 000 000 and ends
             early or never. Seen by the exact compare. The overcurrent is
             released once En has fallen, so the retry does not trip strike 3
             (see the run's note on the 20 ms base at the latching entry).
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await trip_once(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 1

    await host_disable(dut, model)
    await wait_ms(dut, model, 0.2)
    await check(dut, model)
    await _h_write_hiccup_base(dut, model, _H_MAX_BASE)
    await host_enable(dut, model)
    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 1 and model.state() == S_RUN

    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    trip_clk = await _h_next_trip_clock(dut, "strike 2 from S_RUN")
    cool_down_ms = model.overcurrent_trip()
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    assert cool_down_ms == 4 * 20, f"model expects a {cool_down_ms} ms cool-down at strike 2"
    low = await _h_cool_down_clocks(dut, trip_clk, 2 * cool_down_ms + 1)
    assert low is not None, f"no retry after strike 2 (base {_H_MAX_BASE} clocks)"
    dut._log.info(f"base {_H_MAX_BASE}: cool-down at strike 2 kept En low {low} clocks")
    _h_check_exact({2: low}, _H_MAX_BASE)

    await settle(dut, model, 0.5)
    await check(dut, model)
    assert model.strikes == 2 and model.state() == S_RUN

    await check_sva(dut, failures_before)


# ---------------------------------------------------------------------------
# Gap closure, pmic_top, 2026-12-15 (groups 1, 3, 4 and 5 of this run)
#   i_duty_count_takes_a_pulse_on_its_own_clock         421.AIM.261
#   i_latch_readback_debounces_the_scr_pin_alone        140.AIM.105
#   i_host_disable_on_the_run_trip_clock                288.AIM.356, 315.AIM.268
# Groups 2, 6 and 7, and 313.AIM.328 and 315.AIM.325 of group 5, are argued
# equivalent in the answer and left for the designer's decision.
# ---------------------------------------------------------------------------
from host_if_constants import ADDR_FAULT_CAUSE
from top_constants import OSC_PERIOD_CLKS



# _I_ADDR_DUTY_COUNT: DUTY_COUNT, as located by the batch A tests (0x13)
_I_ADDR_DUTY_COUNT = 0x13
# _I_DUTY_ON_CLKS: two on-times the modulator alternates between, so every
#                  measured pulse changes the register
_I_DUTY_ON_CLKS = (37, 66)
# _I_DUTY_LEAD_CYCLES: modulator periods between the reference rising edge and
#                      the pulse whose width is changed, room for the read frame
#                      to start before that pulse ends
_I_DUTY_LEAD_CYCLES = 20
# _I_DUTY_READ_NEW_NS / _I_DUTY_READ_OLD_NS: start of a one-byte DUTY_COUNT read
#   (CS_n falling) relative to the modulator's falling edge that ends the
#   changed pulse. Measured on the design: a read starting 16130 ns before that
#   edge returns the new width, one starting a clock earlier (16150 ns) the old
#   one. The read's own sampling point sits about 16 us into the frame, so the
#   boundary is where DUTY_COUNT takes the new value, a fixed number of clocks
#   after the modulator's pin edge.
_I_DUTY_READ_NEW_NS = -16_130
_I_DUTY_READ_OLD_NS = -16_150


async def _i_read_at(dut, cs_fall_ns, address, count=1):

    """
    Purpose: A read whose frame starts (CS_n falls) at cs_fall_ns, a falling
             clock edge: the SPI driver starts on the first falling edge after
             it is called. One int, low byte first.
    """
    await Timer(cs_fall_ns - 15 - get_sim_time("ns"), "ns")
    return await read_register(dut, address, count)


async def _i_duty_read_around_fall(dut, on_clks, offset_ns):

    """
    Purpose: Make one modulator pulse on_clks wide, _I_DUTY_LEAD_CYCLES periods
             after the next rising edge, and read DUTY_COUNT with the frame
             starting offset_ns from that pulse's falling edge. Returns the value
             read and the falling edge's time, checked against its prediction.
    """
    await RisingEdge(dut.Osc_in)
    rise = get_sim_time("ns") + _I_DUTY_LEAD_CYCLES * OSC_PERIOD_CLKS * CLK_PERIOD_NS
    fall = rise + on_clks * CLK_PERIOD_NS
    task = cocotb.start_soon(_i_read_at(dut, fall + offset_ns, _I_ADDR_DUTY_COUNT))
    await Timer(rise + CLK_PERIOD_NS // 2 - get_sim_time("ns"), "ns")
    dut.osc_on_clks.value = on_clks
    await FallingEdge(dut.Osc_in)
    assert get_sim_time("ns") == fall, f"modulator fell at {get_sim_time('ns')} ns, predicted {fall} ns"
    value = await task
    await ClockCycles(dut.clk, 3 * OSC_PERIOD_CLKS)
    return value


@cocotb.test(skip=not TELEMETRY)
async def i_duty_count_takes_a_pulse_on_its_own_clock(dut):

    """
    Purpose: Gap group 1 (duty and period compared with the modulator's own
             pulses). DUTY_COUNT is measured on the synchronised modulator, so it
             takes a new pulse width a fixed number of clocks after the pulse's
             falling edge at the pin. With the modulator alternating between two
             on-times, a read placed one clock before that moment must still
             return the previous width and one placed on it the new width, in
             both directions and on repeated pulses. A measurement taken from the
             raw, unsynchronised Osc_in pin moves two clocks earlier and returns
             the new width too soon.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await FallingEdge(dut.clk)
    dut.osc_on_clks.value = _I_DUTY_ON_CLKS[0]
    await ClockCycles(dut.clk, 3 * OSC_PERIOD_CLKS)

    previous = _I_DUTY_ON_CLKS[0]
    for step in range(4):
        new = _I_DUTY_ON_CLKS[(step + 1) % 2]
        early = await _i_duty_read_around_fall(dut, new, _I_DUTY_READ_OLD_NS)
        assert early == previous - 1, \
            (f"DUTY_COUNT read {early} one clock before the {new}-clock pulse is taken, "
             f"wanted the previous pulse's {previous - 1}: the count follows the raw pin")
        dut.osc_on_clks.value = previous
        await ClockCycles(dut.clk, 3 * OSC_PERIOD_CLKS)
        on_time = await _i_duty_read_around_fall(dut, new, _I_DUTY_READ_NEW_NS)
        assert on_time == new - 1, \
            f"DUTY_COUNT read {on_time} on the clock the {new}-clock pulse is taken, wanted {new - 1}"
        previous = new

    await check_sva(dut, failures_before)




# _I_LATCH_READ_SET_NS / _I_LATCH_READ_CLEAR_NS: start of a STATUS read (CS_n
#   falling) after the SCR's latch_stat pin rises, for a read that must see
#   STATUS[3] set, and one a clock earlier that must still see it clear.
#   Measured on the design with the SCR set by the CPLD's own latch_out: the
#   1 ms read-back debounce plus the read's sampling point about 16 us into the
#   frame puts the boundary 983850 ns after the pin edge.
_I_LATCH_READ_SET_NS = 983_850
_I_LATCH_READ_CLEAR_NS = 983_830


async def _i_latch_by_strike(dut, model):

    """
    Purpose: From a reset, run the strikes out as fast as the thresholds allow -
             one strike latches (MAX_STRIKES 1) and one faulted soft-start sample
             trips (TRIP_SS 1) - so the CPLD's latch_out sets the SCR. Returns
             the time the latch_stat pin rose.
    """
    await press_reset_button(dut, model)
    await configure_fast_timers(dut)
    await write_live_thresholds(dut, trip_ss=1, max_strikes=1)
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    dut.en_from_switch.value = 1
    await RisingEdge(dut.latch_out)
    out_ns = get_sim_time("ns")
    await RisingEdge(dut.latch_stat)
    pin_ns = get_sim_time("ns")
    assert pin_ns - out_ns == CLK_PERIOD_NS, \
        f"the SCR pin rose {pin_ns - out_ns} ns after latch_out, the harness sets it on the next clock"
    return pin_ns


@cocotb.test(skip=not TELEMETRY)
async def i_latch_readback_debounces_the_scr_pin_alone(dut):

    """
    Purpose: Gap group 3 (latch_stat checked to follow the SCR alone). STATUS[3]
             is the debounced read-back of the SCR pin, so when the CPLD's own
             strike latch sets the SCR, the bit sets a fixed time after the
             latch_stat pin rises - the same 1 ms debounce as for any other SCR
             trip - and not earlier. A read placed one clock before that moment
             must find the bit clear, one on it set. A read-back that also takes
             the CPLD's latch_out before debouncing starts its debounce three
             clocks before the SCR pin is seen, and sets the bit early.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    for offset_ns, wanted in ((_I_LATCH_READ_CLEAR_NS, 0), (_I_LATCH_READ_SET_NS, 1),
                              (_I_LATCH_READ_CLEAR_NS, 0)):
        pin_ns = await _i_latch_by_strike(dut, model)
        status = await _i_read_at(dut, pin_ns + offset_ns, ADDR_STATUS)
        assert (status >> 3) & 1 == wanted, \
            (f"STATUS latch bit {(status >> 3) & 1} in a read starting {offset_ns} ns after the SCR pin "
             f"rose, wanted {wanted}: the read-back must debounce the SCR pin alone")
        assert int(dut.latch_out.value) == 1 and int(dut.En.value) == 0, "the strike latch let go before the read"

    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    await press_reset_button(dut, model)
    await check_sva(dut, failures_before)



# _I_ON_CLKS: a one-clock modulator pulse, so the clean-run cycle boundary (the
#             modulator's falling edge) comes on the clock right after the
#             run-window sample taken at its rising edge
_I_ON_CLKS = 1
# _I_RAMP_CYCLES: modulator cycles of the fast soft start, counted in falling
#                 edges from En rising: one ceiling step per cycle from the floor
_I_RAMP_CYCLES = (MAX_ON_COUNTS - MIN_ON_COUNTS) * 1
# _I_RUN_CYCLES_FIRST: cycles into S_RUN before the calibration trip
_I_RUN_CYCLES_FIRST = 10
# _I_LEAD_CYCLES: modulator cycles between the moment the host disable is
#                 scheduled and the trip it has to meet; the disable frame takes
#                 about 15 cycles to commit
_I_LEAD_CYCLES = 30
# _I_ADDR_CLEAN_RUN: CLEAN_RUN, three bytes, low byte first
_I_ADDR_CLEAN_RUN = 0x58
# _I_FAULT_OC: the overcurrent bit of the fault record
_I_FAULT_OC = 0x01


async def _i_falls(dut, count):

    """
    Purpose: Wait for count falling edges of the modulator; the time of the last.
    """
    for _ in range(count):
        await FallingEdge(dut.Osc_in)
    return get_sim_time("ns")


async def _i_falls_after_en(dut, count):

    """
    Purpose: Wait for En to rise, then for count falling edges of the modulator;
             the time of the last.
    """
    await RisingEdge(dut.En)
    return await _i_falls(dut, count)


async def _i_disable_at(dut, model, cs_fall_ns):

    """
    Purpose: A keyed host disable whose frame starts (CS_n falls) at cs_fall_ns,
             a falling clock edge: the SPI driver starts on the first falling
             edge after it is called.
    """
    await Timer(cs_fall_ns - 15 - get_sim_time("ns"), "ns")
    await host_disable(dut, model)


@cocotb.test(skip=not TELEMETRY)
async def i_host_disable_on_the_run_trip_clock(dut):

    """
    Purpose: Gap groups 4 and 5 (a host disable mid-window; the clean-run cycle
             edge with a window trip). A host disable commits on the very clock
             on which a run-window trip completes, on the cycle that would
             complete the clean run, with one strike outstanding. The disable
             wins (S_OFF, no hiccup), but the window trip is still a real
             overcurrent on a running converter: the fault record must hold the
             overcurrent bit, and the trip must break the clean run, so the
             strike is kept. A fault arbiter reset by the host disable loses both;
             a clean run broken by the soft-start trip instead loses the strike.
             The trip-to-En and disable-to-En delays are measured first on the
             same converter, so the two are placed on one clock by the pins.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut)
    await write_live_thresholds(dut, trip_run=1)
    target = await read_register(dut, _I_ADDR_CLEAN_RUN, 3)
    await FallingEdge(dut.clk)
    dut.osc_on_clks.value = _I_ON_CLKS
    dut.en_from_switch.value = 1

    # 1. a run-window trip alone: modulator rise to En falling
    await RisingEdge(dut.En)
    await _i_falls(dut, _I_RAMP_CYCLES + _I_RUN_CYCLES_FIRST)
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    await RisingEdge(dut.Osc_in)
    rise_ns = get_sim_time("ns")
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    await FallingEdge(dut.En)
    trip_to_en = get_sim_time("ns") - rise_ns
    assert 0 < trip_to_en < 20 * CLK_PERIOD_NS, \
        f"En fell {trip_to_en} ns after the faulted sample, not within 20 clocks of the trip"
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == STATUS_STATE_HICCUP, f"STATUS state {status & 0x3} after the trip, wanted S_HICCUP"

    # 2. a host disable alone, in S_RUN after the retry: CS_n falling to En falling
    await RisingEdge(dut.En)
    await _i_falls(dut, _I_RAMP_CYCLES + _I_RUN_CYCLES_FIRST)
    task = cocotb.start_soon(host_disable(dut, model))
    await FallingEdge(dut.CS_n)
    cs_ns = get_sim_time("ns")
    await FallingEdge(dut.En)
    disable_to_en = get_sim_time("ns") - cs_ns
    await task
    strikes = await read_register(dut, ADDR_STRIKE_LEVEL)
    assert strikes == 1, f"STRIKE_LEVEL {strikes} after one trip and a host disable, wanted 1"
    await read_register(dut, ADDR_FAULT_CAUSE, 4)
    record = await read_register(dut, ADDR_FAULT_CAUSE)
    assert record == 0, f"fault record {record:#04x} after the clearing read, wanted 0"

    # 3. the two on one clock, on the cycle that completes the clean run
    # the converter can start before the enable frame has returned, so the
    # count from En rising is armed first
    counted = cocotb.start_soon(_i_falls_after_en(dut, _I_RAMP_CYCLES + target - 1 - _I_LEAD_CYCLES))
    await host_enable(dut, model)
    t0 = await counted
    trip_rise = t0 + (_I_LEAD_CYCLES * OSC_PERIOD_CLKS + OSC_PERIOD_CLKS - _I_ON_CLKS) * CLK_PERIOD_NS
    # the host disable pulls En down on the clock it commits, the trip a clock
    # after its window count crosses, through the state register: the disable
    # lands on the trip's clock when its En edge comes one clock earlier
    en_fall = trip_rise + trip_to_en - CLK_PERIOD_NS
    task = cocotb.start_soon(_i_disable_at(dut, model, en_fall - disable_to_en))
    await _i_falls(dut, _I_LEAD_CYCLES)
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 1
    await RisingEdge(dut.Osc_in)
    assert get_sim_time("ns") == trip_rise, \
        f"modulator rose at {get_sim_time('ns')} ns, predicted {trip_rise} ns"
    await FallingEdge(dut.clk)
    dut.overcurrent.value = 0
    await FallingEdge(dut.En)
    assert get_sim_time("ns") == en_fall, \
        f"En fell at {get_sim_time('ns')} ns, wanted {en_fall} ns: the disable did not commit on the trip's clock"
    await task

    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_OFF, \
        f"STATUS state {status & 0x3}: the host disable did not win over the trip on the same clock"
    strikes = await read_register(dut, ADDR_STRIKE_LEVEL)
    assert strikes == 1, \
        f"STRIKE_LEVEL {strikes}, wanted 1: the window trip on the last clean-run cycle must break the clean run"
    record = await read_register(dut, ADDR_FAULT_CAUSE)
    assert record & _I_FAULT_OC, \
        f"fault record {record:#04x} without the overcurrent bit: the window trip on the disable's clock was lost"

    await check_sva(dut, failures_before)


# ---------------------------------------------------------------------------
# Gap closure, pmic_top, 2026-12-16 (group 1 of this run)
#   j_latch_stops_the_supervisor_before_the_scr_readback   272.AIM.375
# ---------------------------------------------------------------------------
@cocotb.test(skip=not TELEMETRY)
async def j_latch_stops_the_supervisor_before_the_scr_readback(dut):

    """
    Purpose: The CPLD's own strike latch takes the supervisor to S_OFF on the
             clock after latch_out rises, during the hiccup entry that earned
             it, without waiting for the SCR read-back. A persistent
             overcurrent from S_RUN reaches MAX_STRIKES; as soon as latch_out
             rises, STATUS is read. The debounced SCR read-back is still
             clear at that point (STATUS[3] = 0), so only latch_out can have
             stopped the supervisor, and STATUS must show S_OFF, not
             S_HICCUP. Then the settled latched state is checked against the
             model.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await RisingEdge(dut.latch_out)
    status = await read_register(dut, ADDR_STATUS)
    assert (status >> 3) & 1 == 0, f"STATUS {status:#04x}: the SCR read-back already reads latched, so the read came too late"
    assert status & 0x3 == S_OFF, \
        f"STATUS state {status & 0x3} right after latch_out rose, wanted S_OFF ({S_OFF}): the strike latch did not stop the supervisor"

    await wait_ms(dut, model, SETTLE_LATCH_MS)
    await set_knob(dut, model, "overcurrent", 0)
    await check(dut, model)
    await check_sva(dut, failures_before)


# K_MISO_ID_ADDR / K_MISO_ID: a register whose bit 7 is set, so the first MISO
#                             rise of its read marks when the data went out
from host_if_constants import ADDR_PMIC_ID as K_MISO_ID_ADDR, PMIC_ID as K_MISO_ID
from host_if_constants import SCK_HALF_PERIOD_NS as K_SCK_HALF_NS
from cocotb.triggers import with_timeout as k_with_timeout


def _k_now_ns():

    """
    Purpose: Simulation time in whole ns.
    """
    return int(round(get_sim_time("ns")))


async def _k_rise_time_ns(signal, timeout_ms):

    """
    Purpose: Time in ns of the next rising edge of signal; fails the test
             if it does not come within timeout_ms.
    """
    await k_with_timeout(RisingEdge(signal), int(timeout_ms * 1_000_000), "ns")
    return _k_now_ns()


async def _k_timed_read(dut, address):

    """
    Purpose: A one-byte read, called on a falling clk edge (the caller's
             job), so its capture clock sits a fixed number of clocks after
             the call. Returns the byte.
    """
    return await read_register(dut, address)


@cocotb.test(skip=not TELEMETRY)
async def k_status_switch_bit_on_the_debounce_edge_clock(dut):

    """
    Purpose: STATUS[4] is the debounced switch itself, not a copy of it one
             clock late. The debounced switch rises on one clock and the
             supervisor leaves S_OFF on the next, so a STATUS read captured on
             exactly that first clock must show the switch bit set while the
             state field still reads S_OFF. A bit fed from a one-clock-late
             copy reads clear there, and one clock later both read set with
             S_SS, so only that single clock tells them apart.
             How the read is aimed: (1) a read of PMIC_ID (bit 7 set) times
             the read's capture clock. MISO turns on at the turnaround byte's
             last SCK rise, and the byte the host receives is the one
             spi_slave loads on the SCK fall half a period after that (it
             loads the first byte once on the turnaround byte's last fall
             and again here, at the first byte boundary of S_READ). (2) A first switch-on from a settled S_OFF
             times switch-to-En, and En rises on the clock after the
             debounced switch did. (3) The switch is let go and allowed to
             debounce low again, and the same switch-on is repeated with the
             STATUS read started so it captures on the clock edge En rises
             on, which takes the value STATUS had in the clock before it. Being off by one clock either way fails the
             test too (bit clear, or state S_SS), so a pass shows the read
             was aimed right.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    # (1) read capture latency: call time to the clock the byte is captured on
    miso_rise = cocotb.start_soon(_k_rise_time_ns(dut.MISO, 1))
    await FallingEdge(dut.clk)
    call_ns = _k_now_ns()
    ident = await _k_timed_read(dut, K_MISO_ID_ADDR)
    assert ident == K_MISO_ID, f"PMIC_ID read {ident:#04x}, wanted {K_MISO_ID:#04x}: the calibration read failed"
    capture_ns = (await miso_rise) + K_SCK_HALF_NS
    read_lead_ns = capture_ns - call_ns

    # (2) first switch-on from S_OFF: switch drive to En rise
    await set_knob(dut, model, "en_from_switch", 1)
    drive_ns = _k_now_ns()
    en_ns = await _k_rise_time_ns(dut.En, SWITCH_DEBOUNCE_MS + 2)
    switch_to_en_ns = en_ns - drive_ns

    # back to a settled S_OFF with the switch debounced low
    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SWITCH_DEBOUNCE_MS + 2)
    await check(dut, model)

    # (3) the same switch-on, with the STATUS read capturing on the edge En rises on
    lead_clks, rem = divmod(switch_to_en_ns - read_lead_ns, CLK_PERIOD_NS)
    assert rem == 0 and lead_clks > 0, \
        f"read timing does not fit: switch to En {switch_to_en_ns} ns, read lead {read_lead_ns} ns"
    await set_knob(dut, model, "en_from_switch", 1)
    drive_ns = _k_now_ns()
    en_rise = cocotb.start_soon(_k_rise_time_ns(dut.En, SWITCH_DEBOUNCE_MS + 2))
    await ClockCycles(dut.clk, lead_clks)
    await FallingEdge(dut.clk)
    status = await _k_timed_read(dut, ADDR_STATUS)
    en_ns = await en_rise
    assert en_ns - drive_ns == switch_to_en_ns, \
        f"switch to En took {en_ns - drive_ns} ns the second time, {switch_to_en_ns} ns the first: the read was not aimed"
    assert status & 0x3 == S_OFF, \
        f"STATUS {status:#04x} on the debounced switch's first clock: state {status & 0x3}, wanted S_OFF ({S_OFF}) - read captured late"
    assert (status >> 4) & 1 == 1, \
        f"STATUS {status:#04x} on the debounced switch's first clock: en_switch bit clear while the debounced switch is already high (state still S_OFF)"

    await settle(dut, model, SETTLE_START_MS)
    await check(dut, model)
    await check_sva(dut, failures_before)


# ---------------------------------------------------------------------------
# Gap closure, pmic_top, 2026-12-31
#   l_aborted_read_of_ftime_2_keeps_the_fault_record   473.AIM.327
#   (the mutation record lists it as pmic_top.378.AIM.327, its line before
#   the comments added to pmic_top.sv moved the reg_file instance down)
# ---------------------------------------------------------------------------
from host_if_constants import ADDR_FTIME_2 as _L_ADDR_FTIME_2, READ_FLAG as _L_READ_FLAG
from host_if_constants import ADDR_TIME_0 as _L_ADDR_TIME_0
from spi_driver import spi_transfer as _l_spi_transfer

# _L_FAULT_OTP: the over-temperature bit of the fault record's cause byte
_L_FAULT_OTP = 0x04
# _L_HEAD_BITS: SCK pulses of a read's command and turnaround bytes
_L_HEAD_BITS = 16
# _L_RECORD_HEAD: bytes 0x1D-0x1F of the record; a read that stops below
#                 0x20 never clears it
_L_RECORD_HEAD = 3
# _L_RECORD_BYTES: the whole record, 0x1D-0x20; a read of it clears it
_L_RECORD_BYTES = 4


async def _l_aborted_read_of_ftime_2(dut, data_bits):

    """
    Purpose: A read of 0x20 the host gives up on: the command and turnaround
             bytes, then data_bits (0 to 7) SCK pulses of the first data
             byte, then CS_n rises before that byte is complete.
    """
    await _l_spi_transfer(dut, [_L_READ_FLAG | _L_ADDR_FTIME_2, 0x00, 0x00],
                          stop_after_bits=_L_HEAD_BITS + data_bits)


@cocotb.test(skip=not TELEMETRY)
async def l_aborted_read_of_ftime_2_keeps_the_fault_record(dut):

    """
    Purpose: The fault record is cleared only by a read whose 0x20 byte has
             been clocked out whole, not by a read of 0x20 that stops
             earlier. spi_slave loads the first read byte and pulses
             rd_first at the turnaround byte's 7th SCK fall, but the byte is
             not delivered until its 8th SCK rise, when rd_byte_done pulses.
             An over-temperature stop from S_RUN leaves a record; reads of
             0x20 are then cut after the turnaround byte and after 1 to 7
             bits of the data byte, and after each the record's first three
             bytes (0x1D-0x1F, a read that never clears it) must read as
             before. A complete read of 0x1D-0x20 must then return the same
             record, with an episode time between the timestamps read just
             before and after the stop, and clear it. A reg_file that counts
             the rd_first strobe as a delivered byte clears the record at
             the first cut read.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    time_before = await read_register(dut, _L_ADDR_TIME_0, 3)
    await otp_episode(dut, model)
    time_after = await read_register(dut, _L_ADDR_TIME_0, 3)
    head = await read_register(dut, ADDR_FAULT_CAUSE, _L_RECORD_HEAD)
    assert head & _L_FAULT_OTP, \
        f"fault record head {head:#08x} without the over-temperature bit after an over-temperature stop"

    for data_bits in range(8):
        await _l_aborted_read_of_ftime_2(dut, data_bits)
        held = await read_register(dut, ADDR_FAULT_CAUSE, _L_RECORD_HEAD)
        assert held == head, \
            (f"fault record head {held:#08x} after a read of 0x20 cut {data_bits} bit(s) into its data byte, "
             f"was {head:#08x}: an undelivered byte cleared the record")

    record = await read_register(dut, ADDR_FAULT_CAUSE, _L_RECORD_BYTES)
    assert record & 0xFFFFFF == head, \
        f"complete record read {record:#010x}, its first three bytes were {head:#08x}"
    episode_ms = record >> 8
    assert time_before <= episode_ms <= time_after, \
        f"record episode time {episode_ms} ms outside the stop's window {time_before}-{time_after} ms"
    cleared = await read_register(dut, ADDR_FAULT_CAUSE)
    assert cleared == 0, f"fault record {cleared:#04x} after the complete read of 0x1D-0x20, wanted 0"

    await check(dut, model)
    await check_sva(dut, failures_before)


# ---------------------------------------------------------------------------
# Gap closure, pmic_top, 2027-01-02
#   m_ramp_ends_in_run_with_the_rail_comparator_low   356.AIM.71
#   m_switch_off_in_soft_start_aborts_the_ramp        358.AIM.330
#   m_strike_latch_keeps_the_fault_record             529.AIM.249
# ---------------------------------------------------------------------------
from host_if_constants import ADDR_TIME_0 as _M_ADDR_TIME_0

# _M_FAULT_OC: the overcurrent bit of the fault record's cause byte
_M_FAULT_OC = 0x01
# _M_RECORD_BYTES: the whole record, 0x1D-0x20: the cause byte, then the
#                  episode time in ms, three bytes, low byte first
_M_RECORD_BYTES = 4
# _M_RESUME_MS: time given to a restarted modulator - many times the fast
#               ramp - in which a ramp still pending would reach S_RUN
_M_RESUME_MS = 2


@cocotb.test(skip=not TELEMETRY)
async def m_ramp_ends_in_run_with_the_rail_comparator_low(dut):

    """
    Purpose: The supervisor moves from S_SS to S_RUN when the soft-start ramp
             is done, whatever the output-rail comparator says: PGOOD_comp
             only qualifies PGOOD (and switch_supply) once in S_RUN. With the
             comparator held low through the switch-on and the ramp, STATUS
             must read S_RUN once the ramp has run, En high and PGOOD low;
             when the comparator then goes high, PGOOD follows after its
             qualification delay. A supervisor that also waits on the
             comparator to leave soft start is still in S_SS.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    await set_knob(dut, model, "PGOOD_comp", 0)
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SETTLE_START_MS)
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_RUN, \
        (f"STATUS state {status & 0x3} after the ramp with the rail comparator low, wanted S_RUN ({S_RUN}): "
         "the end of soft start must not wait on PGOOD_comp")
    assert int(dut.En.value) == 1 and int(dut.PGOOD.value) == 0, \
        f"En {int(dut.En.value)}, PGOOD {int(dut.PGOOD.value)} in S_RUN with the rail comparator low, wanted 1, 0"
    await check(dut, model)

    await set_knob(dut, model, "PGOOD_comp", 1)
    await wait_ms(dut, model, SETTLE_PGOOD_MS)
    await check(dut, model, pgood_settled=True)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def m_switch_off_in_soft_start_aborts_the_ramp(dut):

    """
    Purpose: Turning the physical enable switch off stops the converter in
             every state, soft start included. The modulator is stopped, so
             the converter is held in S_SS with En high; the switch is then
             turned off, and once its debounce has run En must be low and
             STATUS must read S_OFF, with the modulator still stopped. When
             the modulator runs again the converter stays in S_OFF: the ramp
             was abandoned, not paused. A supervisor that ignores the switch
             in S_SS keeps En high until the ramp can finish.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await configure_fast_timers(dut, model)

    dut.osc_on_clks.value = 0
    await set_knob(dut, model, "en_from_switch", 1)
    await wait_ms(dut, model, SETTLE_START_MS)
    status = await read_register(dut, ADDR_STATUS)
    assert status & 0x3 == S_SS and int(dut.En.value) == 1, \
        f"STATUS state {status & 0x3}, En {int(dut.En.value)} with the modulator stopped, wanted S_SS, 1"

    await set_knob(dut, model, "en_from_switch", 0)
    await wait_ms(dut, model, SETTLE_START_MS)
    status = await read_register(dut, ADDR_STATUS)
    assert int(dut.En.value) == 0 and status & 0x3 == S_OFF, \
        (f"En {int(dut.En.value)}, STATUS state {status & 0x3} after the switch was turned off in soft start, "
         f"wanted 0, S_OFF ({S_OFF})")
    assert int(dut.PWM_out.value) == 0 and int(dut.PGOOD.value) == 0

    dut.osc_on_clks.value = OSC_ON_NOMINAL
    await wait_ms(dut, model, _M_RESUME_MS)
    status = await read_register(dut, ADDR_STATUS)
    assert int(dut.En.value) == 0 and status & 0x3 == S_OFF, \
        (f"En {int(dut.En.value)}, STATUS state {status & 0x3} once the modulator ran again with the switch off, "
         f"wanted 0, S_OFF ({S_OFF}): the abandoned ramp resumed")
    await check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test(skip=not TELEMETRY)
async def m_strike_latch_keeps_the_fault_record(dut):

    """
    Purpose: The fault record is what the host reads to learn why the
             converter stopped, so the strike latch must not clear it. An
             overcurrent that never clears runs the strikes out from S_RUN
             and the latch trips; the record 0x1D-0x20 must then hold the
             overcurrent bit and an episode time between the timestamps
             read just before the overcurrent and after the latch. A fault
             log held in reset while latch_out is high reads zero.
    """
    model = SupervisorModel()
    failures_before = await start(dut, model)
    await bring_up(dut, model, pgood=False)

    time_before = await read_register(dut, _M_ADDR_TIME_0, 3)
    await set_knob(dut, model, "overcurrent", 1)
    model.persistent_overcurrent()
    await wait_ms(dut, model, SETTLE_LATCH_MS)
    await check(dut, model)
    assert int(dut.latch_out.value) == 1, "the strike latch did not trip under a persistent overcurrent"
    time_after = await read_register(dut, _M_ADDR_TIME_0, 3)

    record = await read_register(dut, ADDR_FAULT_CAUSE, _M_RECORD_BYTES)
    assert record & _M_FAULT_OC, \
        f"fault record {record:#010x} without the overcurrent bit after the strike latch: the record was lost"
    episode_ms = record >> 8
    assert time_before <= episode_ms <= time_after, \
        f"record episode time {episode_ms} ms outside the overcurrent's window {time_before}-{time_after} ms"

    await set_knob(dut, model, "overcurrent", 0)
    await press_reset_button(dut, model)
    await check_sva(dut, failures_before)
