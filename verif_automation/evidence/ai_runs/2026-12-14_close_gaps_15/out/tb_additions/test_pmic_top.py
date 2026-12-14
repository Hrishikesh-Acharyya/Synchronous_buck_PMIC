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
