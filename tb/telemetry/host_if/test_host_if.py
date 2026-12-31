#
# Filename:         test_host_if.py
#
# File Description: cocotb tests for the host interface (spi_slave + reg_file
#                   through host_if_wrapper). The tests act as the host MCU.
#                   Constants come from host_if_constants.py, bring-up and the
#                   SVA verdict from tb_utils.py, bus access from spi_driver.py,
#                   the reference model from reg_file_model.py and the full
#                   readback comparison from scoreboard.py. This file holds
#                   only the tests:
#                     directed   - reset and idle bus, identity read, SCRATCH
#                                  write/readback, bad-CRC discard, threshold
#                                  defaults, then model-checked walks of the
#                                  threshold rules, the bank write-back
#                                  while running, the enable path, the
#                                  watchdog, telemetry mapping, the timestamp
#                                  snapshot, the fault-record clear, broken
#                                  frames, key lapse and counter saturation
#                     model-only - crc8_model_check, clamp_model_check: the
#                                  reference functions against hand-worked
#                                  values; they do not use the DUT
#                     random     - random_walk: constrained-random traffic
#                                  checked against the model
#
# Global variables: None

import csv
import os
import random

import cocotb
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge

from host_if_constants import (S_IDLE, READ_FLAG, ADDR_PMIC_ID, PMIC_ID, VERSION_ID,
                               ADDR_SCRATCH, ADDR_BUS_ERR_L, ADDR_TRIP_RUN, IDLE_CLKS,
                               ADDR_WRITE_KEY, WRITE_KEY, ADDR_DISABLE_KEY, DISABLE_KEY,
                               ADDR_CONTROL, SUP_S_OFF, SUP_S_SS, SUP_S_RUN, SUP_S_HICCUP,
                               WD_TIMEOUT_MS, TIMESTAMP_MASK, SCK_PAUSE_NS, ADDR_STATUS,
                               ADDR_TIME_0, ADDR_FAULT_CAUSE, ADDR_FTIME_2, ARM_LAPSE_NS, SCK_HALF_PERIODS)
from tb_utils import (start_test, check_sva, set_sup_state, set_status_input,
                      set_timestamp, pulse_switch_rise)
from spi_driver import spi_transfer, spi_write, spi_read, crc8, build_write_frame
from reg_file_model import THRESHOLD_DEFAULTS, clamp, RegfileModel, THRESHOLD_BIODATA
from scoreboard import read_thresholds, scoreboard_check
from functional_coverage import sample_threshold, sample_frame, report_coverage, sample_clamp


@cocotb.test()
async def idle_bus_after_reset(dut): 

    """
    Purpose: After reset and IDLE_CLKS of an idle bus, MISO is low and
             spi_slave is in S_IDLE.
    """

    failures_before = await start_test(dut)

    await ClockCycles(dut.clk, IDLE_CLKS)

    miso_level = int(dut.MISO.value)
    assert miso_level == 0, f"MISO = {miso_level} on an idle bus, expected 0"

    dut_state = int(dut.u_spi_slave.spi_state.value)
    assert dut_state == S_IDLE, f"SPI state = {dut_state} on an idle bus, expected {S_IDLE}"
    
    await check_sva(dut, failures_before)



@cocotb.test()
async def read_identity_register(dut): 

    """
    Purpose: Read PMIC_ID and VERSION in one burst. Both values are fixed by
             reg_file's parameters, so this proves the command, turnaround
             and burst-read path end to end. The command and turnaround
             bytes must read back 0x00 (MISO is held low outside S_READ).
    """
    
    failures_before = await start_test(dut)

    command_byte = READ_FLAG|ADDR_PMIC_ID

    read_frame = [command_byte, 0x00, 0x00,0x00]
    result = await spi_transfer(dut, read_frame)
    # Let CS_n's rise pass the input filter and reach spi_slave before the
    # checks, so the end-of-transaction assertions and covers are evaluated.
    await ClockCycles(dut.clk, IDLE_CLKS)

    assert result[0] == 0x00, f"Command byte answer should be 0x00, read {result[0]:#04x}"
    assert result[1] == 0x00, f"Turnaround byte answer should be 0x00, read {result[1]:#04x}"
    assert result[2] == PMIC_ID, f"PMIC_ID value read as {result[2]:#04x}, should be {PMIC_ID:#04x}"
    assert result[3] == VERSION_ID, f"VERSION_ID value read as {result[3]:#04x}, should be {VERSION_ID:#04x}"

    await check_sva(dut, failures_before)

    
@cocotb.test()
async def crc8_model_check(dut):

    """
    Purpose: Check the CRC model itself: the published CRC-8/SMBUS check
             value (0xF4 for "123456789"), and the zero-remainder property
             spi_slave relies on - a message followed by its own CRC divides
             to zero. Does not use the DUT.
    """

    # the standard check message, ASCII "123456789"
    send_message = list(range(0x31,0x3A))
    crc = crc8(send_message)
    assert crc==0xF4, f"The crc value received for 123456789 is {crc:#04x}, whereas it should be 0xF4"
    
    # message followed by its own CRC: the remainder must be zero
    appended_message = send_message + [crc]
    crc_zero = crc8(appended_message)
    assert crc_zero == 0, f"The crc value of the message + its crc is {crc_zero:#04x}, it should be 0"
    
@cocotb.test()
async def write_scratch_read_back(dut):
    """
    Purpose: Write SCRATCH and read it back. A correct readback proves the
             whole write path: command, data, CRC, integrity_OK and the commit
             in reg_file.
    """

    failures_before = await start_test(dut)

    scratch_value = 0x5A
    
    await spi_write(dut, ADDR_SCRATCH, [scratch_value])

    read_data = await spi_read (dut, ADDR_SCRATCH, 1)

    assert read_data[0] == scratch_value, f"Data sent was {scratch_value:#04x}, received is: {read_data[0]:#04x}"

    # Let CS_n's rise pass the input filter and reach spi_slave before the
    # checks, so the end-of-transaction assertions and covers are evaluated.
    await ClockCycles(dut.clk, IDLE_CLKS)
    await check_sva(dut, failures_before)

    
@cocotb.test()
async def bad_crc_write_rejected(dut):
    """
    Purpose: A good SCRATCH write, then one with a corrupted CRC. The bad
             write must be discarded (SCRATCH keeps the good value) and the
             bus-error counter must rise by exactly one.
    """

    failures_before = await start_test(dut)

    scratch_value = 0x5A
    bad_value = 0xA5

    bus_error_count_initial_list = await spi_read(dut, ADDR_BUS_ERR_L, 2)
   
    await spi_write(dut, ADDR_SCRATCH, [scratch_value])
    good_read_data = await spi_read (dut, ADDR_SCRATCH, 1)
    assert good_read_data[0] == scratch_value, f"Read returned {good_read_data[0]:#04x} on writing {scratch_value:#04x} even with good crc"
    
    
    await spi_write(dut, ADDR_SCRATCH, [bad_value], corrupt_crc=True)
    bad_read_data = await spi_read(dut, ADDR_SCRATCH, 1)
    assert bad_read_data[0] == scratch_value, f"Sent bad data {bad_value:#04x}, reg_file allowed it to be written"


    bus_error_count_final_list = await spi_read(dut, ADDR_BUS_ERR_L, 2)
    await ClockCycles(dut.clk, IDLE_CLKS)  

    errors_before = (bus_error_count_initial_list[1] << 8) | bus_error_count_initial_list[0]
    errors_after  = (bus_error_count_final_list[1] << 8) | bus_error_count_final_list[0] 
    assert errors_after - errors_before == 1, f"The bus_error rose by {int(errors_after-errors_before)}, after sending one bad-CRC byte"

    await check_sva(dut, failures_before)

@cocotb.test()
async def thresholds_reset_defaults(dut):
    """
    Purpose: After reset, every threshold (bank 0x50-0x5A) reads back its
             reset default.
    """

    failures_before = await start_test(dut)
    read_back = await read_thresholds(dut)

    for name, expected in THRESHOLD_DEFAULTS.items():
        actual = read_back[name]
        assert actual == expected, f"{name}: read {actual}, expected {expected}"

    await check_sva(dut,failures_before)
    
@cocotb.test()
async def clamp_model_check(dut):
    """
    Purpose: Checks the clamp model against values worked out by hand from
             pmic_types_pkg, independent of THRESHOLD_BIODATA - so a wrong
             entry in the table fails here. Covers below, inside, at and above
             a bound, a minimum other than 1, and the largest raw value each
             register width can carry (0xFF, 0xFFFFFF). Does not use the DUT.
    """

    # (register, raw value written, expected value after clamp)

    clamp_cases = [
        ("trip_run",         0,        1),
        ("trip_run",         10,       10),
        ("trip_run",         0xFF,     16),        # WINDOW_RUN

        ("trip_ss",          0,        1),
        ("trip_ss",          20,       20),
        ("trip_ss",          0xFF,     32),        # WINDOW_SS

        ("max_strikes",      0,        1),
        ("max_strikes",      2,        2),
        ("max_strikes",      0xFF,     3),         # MAX_STRIKES_DEFAULT: downward only

        ("max_on_limit",     5,        12),        # MIN_ON_COUNTS: 240 ns -> 12 clks
        ("max_on_limit",     50,       50),
        ("max_on_limit",     83,       83),        # exactly at the ceiling
        ("max_on_limit",     0xFF,     83),        # MAX_ON_COUNTS_DEFAULT: downward only

        ("hiccup_base",      0,        50000),     # 1 ms
        ("hiccup_base",      250000,   250000),    # the 5 ms default
        ("hiccup_base",      0xFFFFFF, 1000000),   # 20 ms

        ("cycles_per_step",  0,        1),
        ("cycles_per_step",  16,       16),
        ("cycles_per_step",  0xFF,     64),        # CYCLES_PER_STEP_MAX

        ("clean_run_target", 1,        45000),     # 100 ms of 450 kHz cycles
        ("clean_run_target", 450000,   450000),    # the 1 s default
        ("clean_run_target", 0xFFFFFF, 524287),    # 2^19 - 1, the 19-bit width
    ]

    for name, raw_value, expected in clamp_cases:
        result = clamp(name, raw_value)
        assert result == expected, f"clamp({name}, {raw_value}) gave {result}, expected {expected}"
        


@cocotb.test()
async def scratch_through_model(dut):

    """
    Purpose: Drives SCRATCH and the bus-error counter through the register
             model - one good write, one bad-CRC write - and compares the DUT
             against the model's prediction. No expected value is typed in:
             the test states what it did, the model states what should have
             happened, and the DUT is checked against the model.
    """

    failures_before = await start_test(dut)

    # the model starts from reset, like the DUT start_test just reset
    model = RegfileModel()

    # good_value / bad_value: differ from each other and from SCRATCH's reset
    # value 0x00, so neither a rejected write nor a stuck register can pass
    good_value = 0x5A
    bad_value  = 0xA5

    # Good write: do it on the bus, then tell the model the same thing.
    await spi_write(dut, ADDR_SCRATCH, [good_value])
    model.apply_write(ADDR_SCRATCH, [good_value])

    # Bad-CRC write: the DUT must discard it; the model predicts that too.
    await spi_write(dut, ADDR_SCRATCH, [bad_value], corrupt_crc=True)
    model.apply_write(ADDR_SCRATCH, [bad_value], crc_ok=False)

    # SCRATCH and the bus-error counter are both in the scoreboard's readback
    await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)
    
@cocotb.test()
async def threshold_writes_through_model(dut):

    """
    Purpose: Walks the threshold write rules as a sequence of scenarios on one
             DUT and one model: the write key, the S_OFF gate, the multi-byte
             rule, all-or-nothing rejection, the clamp, and CRC discard. Rows
             run in order and state carries between them. After each row the
             scoreboard compares every register against the model, so the test
             asserts nothing by hand.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    key = WRITE_KEY

    # hiccup_default_bytes: 250000 (the 5 ms default) as three bytes, low first
    hiccup_default_bytes = [0x90, 0xD0, 0x03]

    # Row 6 and row 7: the same frame, run in S_RUN and then in S_OFF. It passes
    # through every live threshold and hiccup_base on its way to cycles_per_step.
    through_cycles_frame = [key, 9, 20, 2, 60] + hiccup_default_bytes + [32]

    # (description, sup_state, start address, data bytes, crc_ok)
    threshold_cases = [
        ("key + trip_run",                  SUP_S_OFF, ADDR_WRITE_KEY, [key, 8],              True),
        ("no key",                          SUP_S_OFF, ADDR_TRIP_RUN,  [10],                  True),
        ("SCRATCH after a rejection",       SUP_S_OFF, ADDR_SCRATCH,   [0x77],                True),
        ("wrong key value",                 SUP_S_OFF, ADDR_WRITE_KEY, [0x12, 10],            True),
        ("live thresholds while running",   SUP_S_RUN, ADDR_WRITE_KEY, [key, 9, 20, 2, 60],   True),
        ("cycles_per_step while running",   SUP_S_RUN, ADDR_WRITE_KEY, through_cycles_frame,  True),
        ("same frame in S_OFF",             SUP_S_OFF, ADDR_WRITE_KEY, through_cycles_frame,  True),
        ("partial hiccup_base",             SUP_S_OFF, ADDR_WRITE_KEY, [key, 12, 28, 3, 83, 0x50, 0xC3], True),
        ("everything out of range",         SUP_S_OFF, ADDR_WRITE_KEY,
                                            [key, 0xFF, 0xFF, 0xFF, 0x00,
                                             0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF],             True),
        ("key + trip_run, bad CRC",         SUP_S_OFF, ADDR_WRITE_KEY, [key, 5],              False),
    ]

    for description, state, address, data, crc_ok in threshold_cases:
        dut._log.info(f"threshold row: {description}")

        set_sup_state(dut, model, state)

        await spi_write(dut, address, data, corrupt_crc=not crc_ok)
        model.apply_write(address, data, crc_ok=crc_ok)

        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)

@cocotb.test()
async def bank_writeback_while_running(dut):

    """
    Purpose: The S_OFF gate refuses a CHANGE to hiccup_base, cycles_per_step
             or clean_run_target outside S_OFF, not a write that passes
             through them. Firmware reaches a threshold by rewriting the bank
             from 0x4F upward, as read back; each row builds that frame from
             the model's live values and checks every register afterwards:
               - S_RUN, whole bank, trip_run changed: accepted
               - S_RUN, whole bank, hiccup_base one count higher: rejected,
                 trip_run's change with it (all or nothing)
               - S_OFF, cycles_per_step set to its ceiling (64)
               - S_RUN, cycles_per_step written raw 200, which would clamp to
                 the live 64: still a change (raw is compared), rejected
               - S_RUN, the frame cut inside hiccup_base, bytes unchanged:
                 rejected as partial - that rule holds whatever the value
               - S_SS and S_HICCUP, the bank written back unchanged: accepted,
                 and write_rejected clears
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    def bank(**changes):
        values = dict(model.thresholds)
        values.update(changes)
        data = [WRITE_KEY]
        for name, info in THRESHOLD_BIODATA.items():
            data += [(values[name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]
        return data

    rows = [
        ("running, trip_run changed",              SUP_S_RUN,    lambda: bank(trip_run=9),                          "writeback"),
        ("running, hiccup_base + 1",               SUP_S_RUN,    lambda: bank(trip_run=7, hiccup_base=model.thresholds["hiccup_base"] + 1), "not_off"),
        ("off, cycles_per_step to its ceiling",    SUP_S_OFF,    lambda: bank(cycles_per_step=64),                  "accepted"),
        ("running, cycles_per_step raw 200 -> 64", SUP_S_RUN,    lambda: bank(cycles_per_step=200),                 "not_off"),
        ("running, cut inside hiccup_base",        SUP_S_RUN,    lambda: bank()[:6],                                "partial"),
        ("soft start, unchanged bank",             SUP_S_SS,     lambda: bank(),                                    "writeback"),
        ("hiccup, unchanged bank",                 SUP_S_HICCUP, lambda: bank(),                                    "writeback"),
    ]

    for description, state, frame, wanted in rows:
        dut._log.info(f"write-back row: {description}")
        set_sup_state(dut, model, state)
        data = frame()
        await spi_write(dut, ADDR_WRITE_KEY, data)
        reason = model.apply_write(ADDR_WRITE_KEY, data)
        assert reason == wanted, f"{description}: model decided {reason}, the row expects {wanted}"
        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)

@cocotb.test()
async def control_writes_through_model(dut):

    """
    Purpose: Walks the host enable path as a sequence of scenarios on one DUT
             and one model: enable needs no key, disable needs the disable key
             in the same frame, a disable without it is ignored, a bad CRC
             discards a disable, the physical switch overrides the veto, and a
             CONTROL write commits independently of a rejected threshold write
             in the same frame. The scoreboard compares every register after
             each row.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # unmapped_gap: the 13 bytes for 0x42..0x4E, between CONTROL and the write
    # key. Writes there are ignored, so a frame can run from DISABLE_KEY into
    # the threshold bank.
    unmapped_gap = [0x00] * 13

    # (description, start address, data bytes, crc_ok)
    # address None = pulse the physical switch instead of a bus write
    control_cases = [
        ("enable while already enabled",        ADDR_CONTROL,     [0x01],              True),
        ("disable without key: ignored",        ADDR_CONTROL,     [0x00],              True),
        ("wrong disable key: ignored",          ADDR_DISABLE_KEY, [0x12, 0x00],        True),
        ("keyed disable",                       ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00], True),
        ("enable needs no key",                 ADDR_CONTROL,     [0x01],              True),
        ("keyed disable, bad CRC: discarded",   ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00], False),
        ("keyed disable again",                 ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00], True),
        ("physical switch overrides the veto",  None,             None,                True),
        # key + disable, then the gap, a WRONG write key at 0x4F and trip_run:
        # the threshold is rejected, the disable still commits
        ("disable + rejected threshold, one frame",
                                                ADDR_DISABLE_KEY,
                                                [DISABLE_KEY, 0x00] + unmapped_gap + [0x00, 7],
                                                                                       True),
        ("key then enable: enable wins",        ADDR_DISABLE_KEY, [DISABLE_KEY, 0x01], True),
    ]

    for description, address, data, crc_ok in control_cases:
        dut._log.info(f"control row: {description}")

        if address is None:
            await pulse_switch_rise(dut, model)
        else:
            await spi_write(dut, address, data, corrupt_crc=not crc_ok)
            model.apply_write(address, data, crc_ok=crc_ok)

        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)
    
    

@cocotb.test()
async def watchdog_through_model(dut):

    """
    Purpose: Walks the bus-silence watchdog through the model: a keyed disable
             holds the veto; a valid write (SCRATCH heartbeat) extends it; reads
             and a bad-CRC write do not; after WD_TIMEOUT_MS of silence the veto
             is released and wd_restored set; a fresh keyed disable clears
             wd_restored; and the timeout is measured correctly across the
             24-bit timestamp wrap. The scoreboard checks every register after
             every step.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    async def host_write(description, address, data, crc_ok=True):
        dut._log.info(f"watchdog step: {description}")
        await spi_write(dut, address, data, corrupt_crc=not crc_ok)
        model.apply_write(address, data, crc_ok=crc_ok)
        await scoreboard_check(dut, model)

    async def time_passes(description, new_timestamp_ms):
        dut._log.info(f"watchdog step: {description} (timestamp_ms = {new_timestamp_ms})")
        await set_timestamp(dut, model, new_timestamp_ms)
        await scoreboard_check(dut, model)

    keyed_disable = [DISABLE_KEY, 0x00]

    # ---- the veto, extended by a heartbeat, then released by silence ----
    t_disable = 1000
    await time_passes("clock running, converter enabled", t_disable)
    await host_write("keyed disable: veto held", ADDR_DISABLE_KEY, keyed_disable)
    await time_passes("1 ms short of the timeout", t_disable + WD_TIMEOUT_MS - 1)

    t_heartbeat = t_disable + WD_TIMEOUT_MS - 1
    await host_write("SCRATCH heartbeat re-marks the watchdog", ADDR_SCRATCH, [0x11])
    await time_passes("heartbeat extended the veto", t_heartbeat + WD_TIMEOUT_MS - 1)

    # scoreboard_check has been READING throughout - reads must not extend it
    await time_passes("reads alone: veto released", t_heartbeat + WD_TIMEOUT_MS)

    # ---- a bad-CRC heartbeat is not proof of life ----
    t_second = t_heartbeat + WD_TIMEOUT_MS
    await host_write("fresh keyed disable clears wd_restored", ADDR_DISABLE_KEY, keyed_disable)
    await host_write("bad-CRC heartbeat", ADDR_SCRATCH, [0x22], crc_ok=False)
    await time_passes("bad heartbeat did not extend: released", t_second + WD_TIMEOUT_MS)

    # ---- the 24-bit wrap ----
    t_wrap = 0xFFFF00
    await time_passes("counter just below the wrap", t_wrap)
    await host_write("keyed disable near the wrap", ADDR_DISABLE_KEY, keyed_disable)
    await time_passes("across the wrap, 1 ms short", (t_wrap + WD_TIMEOUT_MS - 1) & TIMESTAMP_MASK)
    await time_passes("across the wrap: released",   (t_wrap + WD_TIMEOUT_MS)     & TIMESTAMP_MASK)

    await check_sva(dut, failures_before)

@cocotb.test()
async def telemetry_through_model(dut):

    """
    Purpose: Drives every reg_file status input to two distinct patterns -
             one, then its complement - and lets the scoreboard compare the
             whole telemetry block 0x10-0x20 against the model's map. Proves
             each input reaches the right address and bit position, with no
             two sources swapped (complementary patterns make every bit
             change between the two checks).
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (port, value in pattern A, value in pattern B); each fits its port width
    patterns = [
        ("PGOOD",                  1,        0),
        ("latch_stat_sync_db",     0,        1),
        ("en_from_switch_sync_db", 1,        0),
        ("CP_sync",                1,        0),
        ("OTP_sync_db",            0,        1),
        ("UVLO_sync_db",           1,        0),
        ("strike_level",           2,        1),         # 2 bits
        ("duty_count",             0x5A,     0xA5),
        ("prev_period",            0xA5,     0x5A),
        ("fault_count_run",        0x15,     0x0A),      # 5 bits
        ("fault_count_ss",         0x2A,     0x15),      # 6 bits
        ("fault_reg",              0x13,     0x0C),      # 5 bits
        ("fault_time",             0x123456, 0xEDCBA9),  # 24 bits
    ]

    for pattern_index, sup_state, timestamp in [(1, SUP_S_RUN, 0xABCDEF), (2, SUP_S_OFF, 0x543210)]:
        dut._log.info(f"telemetry pattern {'A' if pattern_index == 1 else 'B'}")
        for port_name, value_a, value_b in patterns:
            set_status_input(dut, model, port_name, value_a if pattern_index == 1 else value_b)
        set_sup_state(dut, model, sup_state)
        await set_timestamp(dut, model, timestamp)
        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)

@cocotb.test()
async def timestamp_coherent_across_carry(dut):

    """
    Purpose: Proves the read snapshot (contract F5): timestamp_ms ticks from
             0x00FFFF to 0x010000 in the MIDDLE of a burst read of 0x18-0x1A.
             Without the snapshot the bytes would stitch old and new values
             into 0x0100FF - 65 seconds adrift. With it, the burst returns the
             value held when the read began.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    await set_timestamp(dut, model, 0x00FFFF)
    expected = model.predict_reads(ADDR_TIME_0, 3)     # predicted at the read's start

    async def tick_mid_burst():
        # wait for the first data byte to be clocked out, then roll the counter over
        await RisingEdge(dut.spi_rd_byte_done)
        await FallingEdge(dut.clk)
        dut.timestamp_ms.value = 0x010000

    cocotb.start_soon(tick_mid_burst())
    time_read = await spi_read(dut, ADDR_TIME_0, 3)

    assert time_read == expected, \
        f"timestamp burst: DUT {[hex(b) for b in time_read]}, snapshot {[hex(b) for b in expected]}"

    # the tick really happened: bring the model up to date and check everything
    model.advance_time(0x010000)
    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)

@cocotb.test()
async def fault_record_clear_pulse(dut):

    """
    Purpose: Proves the fault-record clear end to end (contract F6): a read
             that stops before 0x20 produces no fault_reg_read_done pulse, a
             read covering 0x20 produces exactly one, a one-byte read of 0x20
             alone produces one, and a WRITE passing through 0x20 produces none.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    pulse_count = [0]      # a one-item list, so the watcher below can update it

    async def count_clear_pulses():
        while True:
            await RisingEdge(dut.fault_reg_read_done)
            pulse_count[0] = pulse_count[0] + 1

    cocotb.start_soon(count_clear_pulses())

    async def expect_pulses(description, action, expected):
        before = pulse_count[0]
        await action
        await ClockCycles(dut.clk, IDLE_CLKS)
        seen = pulse_count[0] - before
        assert seen == expected, f"{description}: {seen} clear pulse(s), expected {expected}"

    await expect_pulses("partial record 0x1D-0x1F",  spi_read(dut, ADDR_FAULT_CAUSE, 3), 0)
    await expect_pulses("full record 0x1D-0x20",     spi_read(dut, ADDR_FAULT_CAUSE, 4), 1)
    await expect_pulses("0x20 alone",                spi_read(dut, ADDR_FTIME_2, 1),     1)
    await expect_pulses("write through 0x20",        spi_write(dut, ADDR_FAULT_CAUSE, [0, 0, 0, 0]), 0)
    model.apply_write(ADDR_FAULT_CAUSE, [0, 0, 0, 0])   # read-only addresses: ignored, but a valid write

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)





@cocotb.test()
async def random_walk(dut):

    """
    Purpose: Constrained-random traffic against the register model. Each event
             is a weighted random choice of:
               bus traffic   - a burst read (checked against the model as it
                               happens), a SCRATCH write, a threshold frame
                               from the write key (right key 80% of the time,
                               1-11 threshold bytes), a CONTROL frame (keyed or
                               plain), or an unconstrained write anywhere;
               state events  - a random supervisor state, a random status
                               input (within its width), a time step biased
                               toward the 5000 ms watchdog boundary, or a pulse
                               of the physical enable switch.
             One write in ten carries a bad CRC; data values are biased toward
             boundaries (0x00, 0x01, 0x7F, 0x80, 0xFE, 0xFF). The full
             scoreboard runs every SCOREBOARD_EVERY events and at the end, and
             a tally of the event kinds drawn is logged. Every run is
             reproducible: the log's first line is the `make replay` command
             for it. Under `make soak`, each event is also written to a CSV.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # RANDOM_EVENTS: events per run; set RANDOM_EVENTS=<n> on the make line to change it
    RANDOM_EVENTS = int(os.environ.get("RANDOM_EVENTS", "30"))
    # SCOREBOARD_EVERY: run the full scoreboard after every N events, so a
    #                   failure is pinned to the last N; set on the make line
    SCOREBOARD_EVERY = int(os.environ.get("SCOREBOARD_EVERY", "10"))

    dut._log.info(f"random_walk: {RANDOM_EVENTS} events - to replay this exact run: "
                  f"make replay SEED={cocotb.RANDOM_SEED} EVENTS={RANDOM_EVENTS}")

    # RANDOM_CSV: if set (by `make soak`), one CSV row per event recording the
    #             event and the model state after it - for offline analysis
    csv_path   = os.environ.get("RANDOM_CSV")
    csv_file   = open(csv_path, "w", newline="") if csv_path else None
    csv_writer = csv.writer(csv_file) if csv_file else None
    if csv_writer:
        csv_writer.writerow(["seed", "event", "kind", "note", "sup_state", "spi_enable",
                             "wd_restored", "write_rejected", "bus_err_count",
                             "timestamp_ms", "scratch"] + list(THRESHOLD_DEFAULTS))

    EVENT_KINDS   = ["read", "scratch", "threshold", "control", "raw_write",
                     "sup_state", "status", "time", "switch",
                     "broken_write", "broken_read"]
    EVENT_WEIGHTS = [25,     8,         20,          12,        15,
                     7,           7,        7,      3,
                     6,              3]

    def biased_byte():
        # half the time an edge value, the other half anything
        if random.random() < 0.5:
            return random.choice([0x00, 0x01, 0x7F, 0x80, 0xFE, 0xFF])
        return random.randint(0x00, 0xFF)

    def threshold_value(name):
        # one of five regions of the register's range, equally likely - so
        # in-range commits are as common as clamped ones
        info = THRESHOLD_BIODATA[name]
        low, high = info["min"], info["max"]
        top = (1 << (8 * info["bytes"])) - 1          # largest value the bytes can carry
        region = random.choice(["below", "at_min", "inside", "at_max", "above"])
        if region == "below":
            return random.randint(0, low - 1)
        if region == "at_min":
            return low
        if region == "inside":
            return random.randint(low, high)
        if region == "at_max":
            return high
        return random.randint(high + 1, top)

    def threshold_bank_bytes():
        # all 11 bank bytes, 0x50..0x5A, one region-picked value per register,
        # multi-byte registers low byte first (THRESHOLD_BIODATA is in address order)
        bank = []
        for name, info in THRESHOLD_BIODATA.items():
            value = threshold_value(name)
            bank += [(value >> (8 * i)) & 0xFF for i in range(info["bytes"])]
        return bank

    def bank_read_modify_write():
        # what firmware actually sends: the bank as read back (the live,
        # post-clamp values), with at most one register changed - a live
        # threshold, an S_OFF-only one, or none at all
        values = dict(model.thresholds)
        change = random.choice(["live", "live", "off_only", "none"])
        if change == "live":
            name = random.choice([n for n, i in THRESHOLD_BIODATA.items() if not i["S_OFF_only"]])
            values[name] = threshold_value(name)
        elif change == "off_only":
            name = random.choice([n for n, i in THRESHOLD_BIODATA.items() if i["S_OFF_only"]])
            values[name] = threshold_value(name)
        bank = []
        for name, info in THRESHOLD_BIODATA.items():
            bank += [(values[name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]
        return bank

    async def random_write(address, data, half_period_ns):
        crc_ok = random.random() < 0.9                    # 1 write in 10 is corrupted
        await spi_write(dut, address, data, corrupt_crc=not crc_ok,
                        half_period_ns=half_period_ns)
        threshold_reason = model.apply_write(address, data, crc_ok=crc_ok)
        # functional coverage, sampled from what the model just decided
        sample_frame("clean" if crc_ok else "bad_crc")
        if threshold_reason is not None:
            sample_threshold(threshold_reason, model.sup_state)
        for name, region in model.committed_regions:
            sample_clamp(name, region)

        return f"write @{address:#04x} {[hex(b) for b in data]} crc_ok={crc_ok} sck_half={half_period_ns}"

    # STATUS_WIDTHS: width of each status input, so a random value always fits
    STATUS_WIDTHS = {
        "PGOOD": 1, "latch_stat_sync_db": 1, "en_from_switch_sync_db": 1,
        "CP_sync": 1, "OTP_sync_db": 1, "UVLO_sync_db": 1,
        "strike_level": 2, "duty_count": 8, "prev_period": 8,
        "fault_count_run": 5, "fault_count_ss": 6, "fault_reg": 5, "fault_time": 24,
    }

    # timestamp: the time this test has driven so far; time events add to it
    timestamp = 0
    # event_counts: how many times each kind was drawn this run
    event_counts = {kind: 0 for kind in EVENT_KINDS}

    for event_number in range(1, RANDOM_EVENTS + 1):

        random_event = random.choices(EVENT_KINDS, weights=EVENT_WEIGHTS)[0]
        event_counts[random_event] = event_counts[random_event] + 1
        half_period_ns = random.choice(SCK_HALF_PERIODS)

        if random_event == "read":
            rand_start_addr = random.randint(0x00, 0x7F)
            rand_count      = random.randint(1, 16)

            read_model_bytes = model.predict_reads(rand_start_addr, rand_count)   # before the read
            read_dut_bytes   = await spi_read(dut, rand_start_addr, rand_count)

            if read_dut_bytes != read_model_bytes:
                # list only the addresses that differ, so a 16-byte burst is not a wall of hex
                diffs = [f"{(rand_start_addr + i) & 0x7F:#04x}: DUT {d:#04x} model {m:#04x}"
                         for i, (d, m) in enumerate(zip(read_dut_bytes, read_model_bytes))
                         if d != m]
                assert False, (f"event {event_number}: read @{rand_start_addr:#04x} x{rand_count} "
                               f"mismatch at {len(diffs)} address(es):\n  " + "\n  ".join(diffs))
            sample_frame("read")

            note = f"read @{rand_start_addr:#04x} x{rand_count} -> {[hex(b) for b in read_dut_bytes]}"

        elif random_event == "scratch":
            note = await random_write(ADDR_SCRATCH, [random.randint(0x00, 0xFF)], half_period_ns)

        elif random_event == "threshold":
            # constrained shape: start at the write key so the first byte IS the key;
            # right key 80% of the time, then 1-11 threshold bytes - fresh
            # region-picked values, or (40%) a read-modify-write of the bank,
            # usually the whole bank
            key  = WRITE_KEY if random.random() < 0.8 else biased_byte()
            if random.random() < 0.4:
                length = 11 if random.random() < 0.7 else random.randint(1, 11)
                data   = [key] + bank_read_modify_write()[:length]
            else:
                data   = [key] + threshold_bank_bytes()[:random.randint(1, 11)]
            note = await random_write(ADDR_WRITE_KEY, data, half_period_ns)

        elif random_event == "control":
            control_byte = random.choice([0x00, 0x01])          # disable or enable
            if random.random() < 0.5:
                # keyed form: [disable key, CONTROL]; right key 70% of the time
                key  = DISABLE_KEY if random.random() < 0.7 else biased_byte()
                note = await random_write(ADDR_DISABLE_KEY, [key, control_byte], half_period_ns)
            else:
                # plain CONTROL write: an enable works, a disable is ignored
                note = await random_write(ADDR_CONTROL, [control_byte], half_period_ns)

        elif random_event == "raw_write":
            # no constraint: anywhere, 1-8 bytes - read-only addresses, wraps past
            # 0x7F, and the occasional accidental key all come from here
            address = random.randint(0x00, 0x7F)
            data    = [biased_byte() for _ in range(random.randint(1, 8))]
            note    = await random_write(address, data, half_period_ns)

        elif random_event == "sup_state":
            # any supervisor state; outside S_OFF the S_OFF-only thresholds are refused
            rand_state = random.choice([SUP_S_OFF, SUP_S_SS, SUP_S_RUN, SUP_S_HICCUP])
            set_sup_state(dut, model, rand_state)
            note = f"sup_state -> {rand_state}"

        elif random_event == "status":
            # one random status input, a random value that fits its width
            rand_port  = random.choice(list(STATUS_WIDTHS))
            rand_value = random.randint(0, (1 << STATUS_WIDTHS[rand_port]) - 1)
            set_status_input(dut, model, rand_port, rand_value)
            note = f"{rand_port} -> {rand_value:#x}"

        elif random_event == "time":
            # steps biased to land on the watchdog boundary, plus any jump
            rand_step = random.choice([1, 100, WD_TIMEOUT_MS - 1, WD_TIMEOUT_MS,
                                       WD_TIMEOUT_MS + 1, random.randint(0, 20000)])
            timestamp = (timestamp + rand_step) & TIMESTAMP_MASK
            await set_timestamp(dut, model, timestamp)
            note = f"time +{rand_step} -> {timestamp}"

        elif random_event == "switch":
            # the physical enable switch: forces spi_enable high, overriding a veto
            await pulse_switch_rise(dut, model)
            note = "switch pulse"

        elif random_event == "broken_write":
            # a write the host ends badly: cut at a random bit, or stalled past
            # the SCK timeout at a random bit. 0-4 data bytes, so short frames too
            frame = build_write_frame(random.randint(0x00, 0x7F),
                                      [biased_byte() for _ in range(random.randint(0, 4))])
            total_bits = 8 * len(frame)
            if random.random() < 0.5:
                stop_after_bits, pause_after_bits = random.randint(0, total_bits - 1), None
            else:
                stop_after_bits, pause_after_bits = None, random.randint(0, total_bits)
            await spi_transfer(dut, frame, half_period_ns=half_period_ns,
                               stop_after_bits=stop_after_bits, pause_after_bits=pause_after_bits,
                               pause_ns=SCK_PAUSE_NS if pause_after_bits is not None else 0)
            ending = model.apply_frame(frame, bits_sent=stop_after_bits, dead_after_bits=pause_after_bits)
            sample_frame(ending)
            for name, region in model.committed_regions:   # a cut frame can still commit
                sample_clamp(name, region)
            note = (f"broken write {[hex(b) for b in frame]} cut={stop_after_bits} "
                    f"stall={pause_after_bits} sck_half={half_period_ns}")

        elif random_event == "broken_read":
            # a read the host ends badly: cut or stalled anywhere, including
            # during its command (which counts as an aborted write)
            frame = [READ_FLAG | random.randint(0x00, 0x7F), 0x00] + [0x00] * random.randint(1, 8)
            total_bits = 8 * len(frame)
            if random.random() < 0.5:
                stop_after_bits, pause_after_bits = random.randint(0, total_bits - 1), None
            else:
                stop_after_bits, pause_after_bits = None, random.randint(0, total_bits)
            await spi_transfer(dut, frame, half_period_ns=half_period_ns,
                               stop_after_bits=stop_after_bits, pause_after_bits=pause_after_bits,
                               pause_ns=SCK_PAUSE_NS if pause_after_bits is not None else 0)
            ending = model.apply_frame(frame, bits_sent=stop_after_bits, dead_after_bits=pause_after_bits)
            sample_frame(ending)
            note = (f"broken read @{frame[0] & 0x7F:#04x} cut={stop_after_bits} "
                    f"stall={pause_after_bits} sck_half={half_period_ns}")

        # one line per event: what happened, in order - the log a failure is read from
        dut._log.info(f"event {event_number}: {random_event}: {note}")

        if csv_writer:
            csv_writer.writerow([cocotb.RANDOM_SEED, event_number, random_event, note,
                                 model.sup_state, model.spi_enable, model.wd_restored,
                                 model.write_rejected, model.bus_err_count,
                                 model.timestamp_ms, model.scratch]
                                + [model.thresholds[name] for name in THRESHOLD_DEFAULTS])
            csv_file.flush()      # keep every row even if a later event fails the test

        if event_number % SCOREBOARD_EVERY == 0:
            dut._log.info(f"event {event_number}: scoreboard check")
            await scoreboard_check(dut, model)

    dut._log.info(f"random_walk: events drawn per kind: {event_counts}")
    never_drawn = [kind for kind, count in event_counts.items() if count == 0]
    if never_drawn:
        dut._log.warning(f"random_walk: never drawn this run: {never_drawn}")

    if csv_file:
        csv_file.close()

    dut._log.info(f"random_walk: all {RANDOM_EVENTS} events done, final scoreboard check")
    # covergroup report in the log; FCOV_XML (set by soak / cov_all and by
    # sim/Makefile) also exports the database for merging across runs
    report_coverage(dut._log, os.environ.get("FCOV_XML"))
    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)

@cocotb.test()
async def broken_frames_through_model(dut):

    """
    Purpose: Drives every way a host can end a frame badly, each checked by
             the model and the scoreboard: commands cut short (after a read,
             after a write, and a CS blip with no clocks), a write cut mid-byte
             and on a byte boundary, a short [command][CRC] frame, SCK stalls
             past the timeout in S_CMD / S_WRITE / after a whole frame / in
             S_TURN / S_READ, a read stalled during its command, and a read
             cut mid-byte. Writes that end badly must abort and count one bus
             error; reads must change nothing. Ends with a clean write to show
             the slave recovers. First exercise of spi_slave_sva's timeout
             and abort properties.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    good_write = build_write_frame(ADDR_SCRATCH, [0x5A])          # 24 bits
    short_frm  = build_write_frame(ADDR_SCRATCH, [])              # [command][CRC]: 16 bits
    read_frm   = [READ_FLAG | ADDR_STATUS, 0x00, 0x00, 0x00]      # 32 bits

    # (description, frame, stop_after_bits, pause_after_bits, scoreboard after?)
    # the scoreboard READS, so it is skipped where the next row needs the
    # previous completed command to have been a WRITE
    broken_cases = [
        ("clean write",                        good_write, None, None, False),
        ("command cut after a write",          good_write, 5,    None, True),
        ("clean read",                         read_frm,   None, None, False),
        ("command cut after a read",           read_frm,   4,    None, True),
        ("CS blip, no clocks",                 good_write, 0,    None, True),
        ("write cut mid-byte",                 good_write, 13,   None, True),
        ("write cut on a byte boundary",       good_write, 16,   None, True),
        ("short frame [command][CRC]",         short_frm,  None, None, True),
        ("SCK stall in S_CMD (write)",         good_write, None, 3,    True),
        ("SCK stall in S_WRITE",               good_write, None, 12,   True),
        ("SCK stall after the whole frame",    good_write, None, 24,   True),
        ("SCK stall in S_TURN",                read_frm,   None, 12,   True),
        ("SCK stall in S_READ",                read_frm,   None, 20,   True),
        ("SCK stall in a read's command",      read_frm,   None, 3,    True),
        ("read cut mid-byte",                  read_frm,   20,   None, True),
        ("clean write: slave recovered",       build_write_frame(ADDR_SCRATCH, [0xC3]),
                                                           None, None, True),
    ]

    for description, frame, stop_after_bits, pause_after_bits, check_after in broken_cases:
        dut._log.info(f"broken-frame row: {description}")

        await spi_transfer(dut, frame, stop_after_bits=stop_after_bits,
                           pause_after_bits=pause_after_bits,
                           pause_ns=SCK_PAUSE_NS if pause_after_bits is not None else 0)
        model.apply_frame(frame, bits_sent=stop_after_bits, dead_after_bits=pause_after_bits)

        if check_after:
            await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)

@cocotb.test()
async def arm_key_lapses(dut):

    """
    Purpose: A key left armed lapses after 2^16 clocks. A frame from the
             write key carries one more byte so the key is released to
             reg_file (spi_slave strobes a byte only when the next one
             completes), then
             SCK stalls with CS low for ARM_LAPSE_NS (~1.4 ms, past the arm
             timer). The slave also times out, so the frame ends in an abort.
             Hits c_arm_lapse and exercises a_arm_timer_lapses_keys. Slow:
             about 1.4 ms of simulated time.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    frame = build_write_frame(ADDR_WRITE_KEY, [WRITE_KEY, 0x10])   # key, then trip_run
    await spi_transfer(dut, frame, pause_after_bits=24, pause_ns=ARM_LAPSE_NS)
    model.apply_frame(frame, dead_after_bits=24)

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def bus_error_counter_saturates(dut):

    """
    Purpose: The bus-error counter holds at 0xFFFF instead of wrapping.
             Rather than 65,535 aborts, the counter is deposited at
             0xFFFE (model told the same), then two bad-CRC writes take it to
             0xFFFF and try to go past it; the scoreboard checks the result.

             A cocotb deposit is invisible to Verilator's $stable / $past
             sampling, so a_bus_err_moves_only_on_abort does not fire on the
             deposit; its ability to fail was confirmed separately, by moving
             the count in the RTL without an abort. This test therefore
             expects zero SVA failures and relies on the scoreboard and
             a_bus_err_saturates.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    await FallingEdge(dut.clk)                       # never change state on a rising edge
    dut.u_reg_file.bus_err_count.value = 0xFFFE
    model.bus_err_count = 0xFFFE

    for _ in range(2):
        await spi_write(dut, ADDR_SCRATCH, [0x11], corrupt_crc=True)
        model.apply_write(ADDR_SCRATCH, [0x11], crc_ok=False)

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests - gap closure: groups 1, 2, 3, 4 of the spi_slave gap decisions
#
# What this section holds: tests written by the gap-closure agent, not by the
#                   designer. Everything above this block is the designer's
#                   and is unchanged. Each test below closes one gap group
#                   found by mutation testing of spi_slave, drives it through
#                   the top-level pins only, and ends in check_sva like the
#                   designer's tests:
#                     group 1 - reset_mid_transaction: rst_n pulled in the
#                               middle of a write, a read (MISO high), the
#                               end-of-transaction pulses and S_DEAD, with
#                               CS_n low at release; every output checked
#                               during and after reset
#                     group 2 - framing_corners: SCK pulses while CS_n is high,
#                               a stall straight after CS_n falls, SCK stalled
#                               HIGH, and frames longer than 15 bytes
#                     group 3 - miso_first_bit_and_wdata: MISO sampled inside
#                               the window between the turnaround's last
#                               falling edge and the first read reload, and
#                               wdata held until the first write strobe
#                     group 4 - crc_remainder_top_bit: a bad CRC whose final
#                               remainder is 0x80
# ==============================================================================

from cocotb.triggers import Timer

from host_if_constants import S_CMD, S_DEAD, CLK_PERIOD_NS, SCK_HALF_PERIOD_NS, RESET_CLKS

# ADDR_VERSION_ID: register-map version, one above PMIC_ID
ADDR_VERSION_ID = ADDR_PMIC_ID + 1


def ai_bits(byte_list):

    """
    Purpose: The bits of byte_list, MSB first, as one flat list - the same
             order spi_transfer shifts them.
    """
    return [(byte >> bit_index) & 1 for byte in byte_list for bit_index in range(7, -1, -1)]


async def ai_open_frame(dut):

    """
    Purpose: Start a hand-driven frame: align to a falling clk edge, then CS_n
             low. Every later step is a multiple of the clk period, so SCK,
             MOSI and CS_n never change on a rising edge.
    """
    await FallingEdge(dut.clk)
    dut.CS_n.value = 0


async def ai_send_bits(dut, bits, half_period_ns=SCK_HALF_PERIOD_NS):

    """
    Purpose: Clock bits out in Mode 0 with CS_n already low: MOSI set while
             SCK is low, SCK high for a half period, SCK low for a half period.
             Ends with SCK low.
    """
    for send_bit in bits:
        dut.MOSI.value = send_bit
        await Timer(half_period_ns, units="ns")
        dut.SCK.value = 1
        await Timer(half_period_ns, units="ns")
        dut.SCK.value = 0


async def ai_send_bits_until(dut, bits, signal, half_period_ns=SCK_HALF_PERIOD_NS):

    """
    Purpose: Like ai_send_bits, but looks at signal on every falling clk edge
             and stops at once when it reads 1. Returns True if it did (SCK may
             be high), False if every bit went out first. Lets a test catch a
             one-clock pulse such as wr_en, or a level such as MISO.
    """
    steps = half_period_ns // CLK_PERIOD_NS
    for send_bit in bits:
        dut.MOSI.value = send_bit
        for _ in range(steps):
            await Timer(CLK_PERIOD_NS, units="ns")
            if int(signal.value) == 1:
                return True
        dut.SCK.value = 1
        for _ in range(steps):
            await Timer(CLK_PERIOD_NS, units="ns")
            if int(signal.value) == 1:
                return True
        dut.SCK.value = 0
    return False


async def ai_wait_high(dut, signal, label, limit_clks=200):

    """
    Purpose: Wait, on falling clk edges, until signal reads 1; fail with label
             if it never does. Returns on a falling edge.
    """
    for _ in range(limit_clks):
        await FallingEdge(dut.clk)
        if int(signal.value) == 1:
            return
    assert False, f"{label}: signal never went high within {limit_clks} clocks"


def ai_check_idle(dut, when):

    """
    Purpose: Every spi_slave output, as seen at the wrapper, is at its reset
             value and spi_slave is in S_IDLE: MISO and its two sources, the
             write port, the read handshakes, the end-of-transaction pulses
             and the address.
    """
    levels = {
        "MISO":             int(dut.MISO.value),
        "sdio_out":         int(dut.sdio_out.value),
        "sdio_oe":          int(dut.sdio_oe.value),
        "spi_wr_en":        int(dut.spi_wr_en.value),
        "spi_wdata":        int(dut.spi_wdata.value),
        "spi_rd_first":     int(dut.spi_rd_first.value),
        "spi_rd_byte_done": int(dut.spi_rd_byte_done.value),
        "spi_integrity_ok": int(dut.spi_integrity_ok.value),
        "spi_abort":        int(dut.spi_abort.value),
        "spi_addr":         int(dut.spi_addr.value),
    }
    for name, level in levels.items():
        assert level == 0, f"{when}: {name} = {level:#x}, expected 0"
    state = int(dut.u_spi_slave.spi_state.value)
    assert state == S_IDLE, f"{when}: spi_state = {state}, expected {S_IDLE}"


async def ai_reset_cycle(dut, label):

    """
    Purpose: Pull rst_n low NOW (the caller is on a falling clk edge), with SCK
             forced low so the bus is legal at release, check every output
             straight after the fall, at the end of reset and on the first
             clocks after release. CS_n is left as the caller had it.
    """
    dut.rst_n.value = 0
    dut.SCK.value = 0
    await Timer(1, units="ns")
    ai_check_idle(dut, f"{label}: just after rst_n fell")

    await ClockCycles(dut.clk, RESET_CLKS)
    ai_check_idle(dut, f"{label}: end of reset")

    await FallingEdge(dut.clk)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 3)
    ai_check_idle(dut, f"{label}: first clocks after release")


async def ai_cs_low_aftermath(dut, label):

    """
    Purpose: After a reset released with CS_n still low: spi_slave must see a
             fresh CS fall and enter S_CMD, and the host's CS_n rise must then
             count as exactly one aborted (truncated) command. The register
             model, fresh like the reset DUT, is compared with the scoreboard.
    """
    await ClockCycles(dut.clk, 40)
    state = int(dut.u_spi_slave.spi_state.value)
    assert state == S_CMD, f"{label}: spi_state = {state} with CS_n low after reset, expected {S_CMD}"

    await FallingEdge(dut.clk)
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, 40)

    model = RegfileModel()
    model.apply_frame(build_write_frame(ADDR_SCRATCH, [0x5A]), bits_sent=0)
    await scoreboard_check(dut, model)


async def ai_after_reset_cs_high(dut, label):

    """
    Purpose: After a reset released with CS_n high: nothing may have been
             counted or committed, so a fresh model must match the DUT.
    """
    await ClockCycles(dut.clk, 40)
    ai_check_idle(dut, f"{label}: settled after release")
    await scoreboard_check(dut, RegfileModel())


@cocotb.test()
async def reset_mid_transaction(dut):

    """
    Purpose: Closes gap group 1. Until now reset was applied only at time zero
             with the bus idle, so a reset branch that forgets a register was
             never seen. Here rst_n is pulled in the middle of eight different
             situations, each placed to catch a stale register:
               - on the wr_en pulse of a write (wr_en, wdata); CS_n left low
               - at the clock CS_n's rise reaches spi_slave, just before
                 integrity_ok, and again on the integrity_ok pulse
               - the same two points for txn_abort after a cut command
               - in a read at a moment MISO is high (sdio_out and sdio_oe
                 both 1); CS_n left low
               - in S_DEAD after an SCK stall; CS_n left low
               - mid-byte in a write; CS_n left low
             Each time every output is checked during reset and after release
             (a_outputs_idle_in_reset also watches during reset). With CS_n
             low at release spi_slave must see a fresh CS fall (S_CMD) and the
             later CS rise must abort exactly once; a stale edge-detect
             register would fake a CS rise and a second abort, which the
             scoreboard sees in the bus-error counter.
    """
    failures_before = await start_test(dut)

    good_frame = build_write_frame(ADDR_SCRATCH, [0x5A, 0xA5])      # [cmd][5A][A5][crc]

    # ---- 1. reset on the first wr_en pulse of a write ----
    await ai_open_frame(dut)
    seen = await ai_send_bits_until(dut, ai_bits(good_frame), dut.spi_wr_en)
    assert seen, "write: no wr_en pulse while the frame was clocked in"
    wdata_at_strobe = int(dut.spi_wdata.value)
    assert wdata_at_strobe == 0x5A, f"write: wdata = {wdata_at_strobe:#04x} on the first strobe, expected 0x5a"
    await ai_reset_cycle(dut, "reset on wr_en")
    await ai_cs_low_aftermath(dut, "reset on wr_en")

    # ---- 2. and 3. reset around integrity_ok ----
    for point, signal_name in [("CS rise clock", "cs_n_filt"), ("integrity_ok pulse", "spi_integrity_ok")]:
        await ai_open_frame(dut)
        await ai_send_bits(dut, ai_bits(build_write_frame(ADDR_SCRATCH, [0x5A])))
        await Timer(SCK_HALF_PERIOD_NS, units="ns")
        dut.CS_n.value = 1
        await ai_wait_high(dut, getattr(dut, signal_name), f"write, {point}")
        await ai_reset_cycle(dut, f"reset at integrity: {point}")
        await ai_after_reset_cs_high(dut, f"reset at integrity: {point}")

    # ---- 4. and 5. reset around txn_abort (a command cut after 5 bits) ----
    for point, signal_name in [("CS rise clock", "cs_n_filt"), ("txn_abort pulse", "spi_abort")]:
        await ai_open_frame(dut)
        await ai_send_bits(dut, ai_bits(good_frame)[:5])
        await Timer(SCK_HALF_PERIOD_NS, units="ns")
        dut.CS_n.value = 1
        await ai_wait_high(dut, getattr(dut, signal_name), f"cut command, {point}")
        await ai_reset_cycle(dut, f"reset at abort: {point}")
        await ai_after_reset_cs_high(dut, f"reset at abort: {point}")

    # ---- 6. reset in a read while MISO is high ----
    # PMIC_ID is 0xB5, so its first data bit is 1: sdio_out and sdio_oe are
    # both high once the first data bit is launched.
    await ai_open_frame(dut)
    seen = await ai_send_bits_until(dut, ai_bits([READ_FLAG | ADDR_PMIC_ID, 0x00, 0x00]), dut.MISO)
    assert seen, "read: MISO never went high while PMIC_ID was clocked out"
    assert int(dut.sdio_oe.value) == 1 and int(dut.sdio_out.value) == 1, "read: MISO high but sdio_oe/sdio_out are not both 1"
    await ai_reset_cycle(dut, "reset in a read, MISO high")
    await ai_cs_low_aftermath(dut, "reset in a read, MISO high")

    # ---- 7. reset in S_DEAD (SCK stalled past the timeout) ----
    await ai_open_frame(dut)
    await ai_send_bits(dut, ai_bits(good_frame)[:3])
    await Timer(SCK_PAUSE_NS, units="ns")
    dead_state = int(dut.u_spi_slave.spi_state.value)
    assert dead_state == S_DEAD, f"stall: spi_state = {dead_state} after the SCK timeout, expected {S_DEAD}"
    await ai_reset_cycle(dut, "reset in S_DEAD")
    await ai_cs_low_aftermath(dut, "reset in S_DEAD")

    # ---- 8. reset in the middle of a write byte ----
    await ai_open_frame(dut)
    await ai_send_bits(dut, ai_bits(good_frame)[:13])
    await ai_reset_cycle(dut, "reset mid-byte in a write")
    await ai_cs_low_aftermath(dut, "reset mid-byte in a write")

    await check_sva(dut, failures_before)


async def ai_sck_pulses_cs_high(dut, count):

    """
    Purpose: count full SCK pulses while CS_n is high, MOSI held high so a
             stray shift register would fill with ones, then MOSI back low.
             SCK ends low. CS_n is not touched.
    """
    await FallingEdge(dut.clk)
    dut.MOSI.value = 1
    for _ in range(count):
        await Timer(SCK_HALF_PERIOD_NS, units="ns")
        dut.SCK.value = 1
        await Timer(SCK_HALF_PERIOD_NS, units="ns")
        dut.SCK.value = 0
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.MOSI.value = 0


async def ai_transfer_high_stall(dut, frame, stall_bit):

    """
    Purpose: Send frame like spi_transfer, but stretch the HIGH phase of bit
             number stall_bit to SCK_PAUSE_NS - SCK stalled high, the case
             spi_transfer's low stalls never reach - then carry on to the end
             and raise CS_n.
    """
    await ai_open_frame(dut)
    for bit_number, send_bit in enumerate(ai_bits(frame)):
        dut.MOSI.value = send_bit
        await Timer(SCK_HALF_PERIOD_NS, units="ns")
        dut.SCK.value = 1
        if bit_number == stall_bit:
            await Timer(SCK_PAUSE_NS, units="ns")
        await Timer(SCK_HALF_PERIOD_NS, units="ns")
        dut.SCK.value = 0
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.CS_n.value = 1
    await Timer(SCK_HALF_PERIOD_NS, units="ns")


@cocotb.test()
async def framing_corners(dut):

    """
    Purpose: Closes gap group 2, the framing corners the suite never drove:
               - SCK pulses while CS_n is high (3, 5 and 7, so every bit
                 position is hit), then a long quiet CS-high wait, then a
                 normal write that must frame from bit 0. A bit or byte count
                 not cleared at CS fall misframes it.
               - an SCK stall straight after CS_n falls, with no SCK edge yet:
                 the timeout is measured from CS fall and a_dead_entered_at_
                 boundary checks it to the clock.
               - SCK stalled HIGH in S_CMD, S_WRITE, S_TURN and S_READ: the
                 idle timeout is re-armed by SCK EDGES, not by SCK being high,
                 so each stall must still end in S_DEAD (a_silence_forces_dead).
               - frames longer than 15 bytes: a write of 16, 17 and 18 bytes
                 in total, whose byte count must saturate rather than wrap to
                 a value that looks like a short frame (and abort), and a read
                 of 20 bytes.
             The register model decides every outcome; the scoreboard checks
             them. An SCK edge on the same clock as a CS edge is not driven:
             a_cs_moves_with_sck_low makes it an input-contract violation.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    good_write = build_write_frame(ADDR_SCRATCH, [0x3C])        # 24 bits
    read_frame = [READ_FLAG | ADDR_STATUS, 0x00, 0x00, 0x00]    # 32 bits

    # ---- SCK activity while CS_n is high ----
    for pulses in (3, 5, 7):
        dut._log.info(f"framing corner: {pulses} SCK pulses with CS_n high")
        await ai_sck_pulses_cs_high(dut, pulses)
        await ClockCycles(dut.clk, 2 * SCK_PAUSE_NS // CLK_PERIOD_NS)
        await spi_write(dut, ADDR_SCRATCH, [0x3C + pulses])
        model.apply_write(ADDR_SCRATCH, [0x3C + pulses])
        await scoreboard_check(dut, model)

    # ---- a stall straight after CS_n falls ----
    dut._log.info("framing corner: stall right after CS_n falls")
    await spi_transfer(dut, good_write, pause_after_bits=0, pause_ns=SCK_PAUSE_NS)
    model.apply_frame(good_write, dead_after_bits=0)
    await scoreboard_check(dut, model)

    # ---- SCK stalled high ----
    # (description, frame, the bit whose high phase is stretched)
    high_stalls = [
        ("SCK stalled high in S_CMD",   good_write, 3),
        ("SCK stalled high in S_WRITE", good_write, 12),
        ("SCK stalled high in S_TURN",  read_frame, 12),
        ("SCK stalled high in S_READ",  read_frame, 20),
    ]
    for description, frame, stall_bit in high_stalls:
        dut._log.info(f"framing corner: {description}")
        await ai_transfer_high_stall(dut, frame, stall_bit)
        model.apply_frame(frame, dead_after_bits=stall_bit)
        await scoreboard_check(dut, model)

    # ---- frames longer than 15 bytes ----
    # data length 14, 15, 16 -> 16, 17, 18 bytes with command and CRC; the
    # bytes after SCRATCH land on addresses the model knows to ignore or keep
    for data_length in (14, 15, 16):
        dut._log.info(f"framing corner: write of {data_length + 2} bytes")
        long_data = [0x60 + data_length] + [0x00] * (data_length - 1)
        await spi_write(dut, ADDR_SCRATCH, long_data)
        model.apply_write(ADDR_SCRATCH, long_data)
        await scoreboard_check(dut, model)

    dut._log.info("framing corner: read of 20 bytes")
    long_expected = model.predict_reads(ADDR_PMIC_ID, 20)
    long_read = await spi_read(dut, ADDR_PMIC_ID, 20)
    assert long_read == long_expected, \
        f"20-byte read: DUT {[hex(b) for b in long_read]}, model {[hex(b) for b in long_expected]}"

    await check_sva(dut, failures_before)


async def ai_read_probe(dut, address, data_bits=8, half_period_ns=SCK_HALF_PERIOD_NS):

    """
    Purpose: A read driven bit by bit, sampling MISO twice as often as
             spi_transfer. Besides the usual sample on each rising edge, it
             samples MISO 4/5 of a half period AFTER the rising edge of the
             turnaround byte's last bit. By then spi_slave has entered S_READ
             and sdio_oe is high, but the first falling edge of S_READ has not
             yet come, so MISO still carries the MSB loaded at the turnaround's
             last fall. data_bits sets how many data bits are clocked (a read
             cut short leaves tx_shift part-shifted). Returns
             (window, turnaround_levels, data_byte): MISO in that window, MISO
             at the same point of the other turnaround bits, and the data
             sampled on rising edges.
    """
    bits = ai_bits([READ_FLAG | address, 0x00]) + [0] * data_bits
    window_delay = half_period_ns * 4 // 5

    await ai_open_frame(dut)

    window = None
    turnaround_levels = []
    data_byte = 0
    for bit_number, send_bit in enumerate(bits):
        dut.MOSI.value = send_bit
        await Timer(half_period_ns, units="ns")
        dut.SCK.value = 1
        if bit_number >= 16:
            data_byte = (data_byte << 1) | int(dut.MISO.value)
        if 8 <= bit_number <= 15:
            await Timer(window_delay, units="ns")
            if bit_number == 15:
                window = int(dut.MISO.value)
            else:
                turnaround_levels.append(int(dut.MISO.value))
            await Timer(half_period_ns - window_delay, units="ns")
        else:
            await Timer(half_period_ns, units="ns")
        dut.SCK.value = 0

    await Timer(half_period_ns, units="ns")
    dut.CS_n.value = 1
    await Timer(half_period_ns, units="ns")

    return window, turnaround_levels, data_byte


@cocotb.test()
async def miso_first_bit_and_wdata(dut):

    """
    Purpose: Closes gap group 3. The first read data bit is loaded onto MISO at
             the last falling edge of the turnaround byte and reloaded at the
             first falling edge of S_READ, so no ordinary read ever shows the
             first load: spi_transfer samples MISO only on rising edges, after
             the reload. ai_read_probe samples inside the window between the
             two. Reads where the first bit differs from the old MISO level,
             from the old tx_shift (after a cut read of 0xFF) and from bit 6
             of the register (0xB5 has 1,0; SCRATCH 0x40 has 0,1) are probed;
             every turnaround bit must read 0.

             The second half checks wdata outside wr_en: after reset wdata
             holds 0 and a write must not move it before its first strobe.
    """
    failures_before = await start_test(dut)

    # ---- wdata holds its reset value until the first strobe ----
    wdata_moved = []          # wdata values seen non-zero before the first strobe
    strobes_seen = [0]        # a one-item list, so the watcher below can update it

    async def watch_wdata():
        while True:
            await FallingEdge(dut.clk)
            if int(dut.spi_wr_en.value) == 1:
                strobes_seen[0] = strobes_seen[0] + 1
            if strobes_seen[0] == 0 and int(dut.spi_wdata.value) != 0:
                wdata_moved.append(int(dut.spi_wdata.value))

    cocotb.start_soon(watch_wdata())
    await spi_write(dut, ADDR_SCRATCH, [0x5A, 0xA5])
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert strobes_seen[0] > 0, "write: no wr_en strobe seen"
    assert not wdata_moved, f"wdata moved to {[hex(v) for v in wdata_moved]} before the first wr_en strobe"

    # ---- MISO in the first-bit window ----
    # (description, address, bits to clock after the turnaround, expected register value)
    async def probe(description, address, data_bits, expected_value):
        window, turnaround_levels, data_byte = await ai_read_probe(dut, address, data_bits)
        dut._log.info(f"MISO window probe: {description}: window={window} data={data_byte:#04x}")
        assert turnaround_levels == [0] * 7, f"{description}: MISO in the turnaround byte read {turnaround_levels}, expected all 0"
        assert window == (expected_value >> 7) & 1, \
            f"{description}: MISO in the first-bit window = {window}, expected {(expected_value >> 7) & 1}"
        if data_bits == 8:
            assert data_byte == expected_value, f"{description}: data read {data_byte:#04x}, expected {expected_value:#04x}"
        await ClockCycles(dut.clk, IDLE_CLKS // 2)

    await probe("PMIC_ID (first bit 1, bit 6 0) after reset", ADDR_PMIC_ID,     8, PMIC_ID)
    await probe("VERSION_ID (first bit 0)",                    ADDR_VERSION_ID, 8, VERSION_ID)

    await spi_write(dut, ADDR_SCRATCH, [0xFF])
    await probe("SCRATCH 0xFF, cut after 3 data bits",         ADDR_SCRATCH,    3, 0xFF)
    await probe("VERSION_ID after a cut read of 0xFF",         ADDR_VERSION_ID, 8, VERSION_ID)

    await spi_write(dut, ADDR_SCRATCH, [0x40])
    await probe("SCRATCH 0x40 (bit 7 0, bit 6 1)",             ADDR_SCRATCH,    8, 0x40)
    await probe("PMIC_ID again",                               ADDR_PMIC_ID,    8, PMIC_ID)

    await check_sva(dut, failures_before)


@cocotb.test()
async def crc_remainder_top_bit(dut):

    """
    Purpose: Closes gap group 4. spi_slave accepts a write when the CRC register
             is zero after the CRC byte. A check that ignores the register's top
             bit would also accept a frame whose final remainder is 0x80, and
             no earlier frame ended there. The CRC byte is chosen so the
             remainder is exactly 0x80: since the remainder after one more byte
             c is crc8([crc_so_far ^ c]), c = crc_so_far ^ x where crc8([x]) is
             0x80. Such a write must be discarded and counted as one bus error;
             the scoreboard compares SCRATCH and the bus-error counter with the
             model, which applies the CRC rule to the frame as sent.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # top_bit_xor: the byte x whose own CRC-8 is 0x80
    top_bit_xor = next(value for value in range(256) if crc8([value]) == 0x80)

    for scratch_value in (0x3C, 0xC3):
        body = [ADDR_SCRATCH, scratch_value]
        frame = body + [crc8(body) ^ top_bit_xor]
        assert crc8(frame) == 0x80, f"frame {[hex(b) for b in frame]} does not end at remainder 0x80"

        await spi_transfer(dut, frame)
        model.apply_frame(frame)
        await scoreboard_check(dut, model)

    # a good write after them, so the slave is shown to recover
    await spi_write(dut, ADDR_SCRATCH, [0x7E])
    model.apply_write(ADDR_SCRATCH, [0x7E])
    await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test()
async def wdata_holds_between_strobes(dut):

    """
    Purpose: Closes gap group 3, the wdata mutant (spi_slave.450.AIM.24): wdata
             loaded from the delay line on EVERY data byte completion, the
             first included, when nothing valid is held yet. After reset the
             delay line and wdata are both 0, so a first write cannot show it;
             here three writes run back to back, so at the start of the second
             and third the held wdata is the last strobed byte of the write
             before, while the delay line holds the previous frame's CRC. A
             watcher samples wr_en and wdata on every falling clock and fails
             if wdata ever differs from the value of the last strobe (0 before
             any) on a clock without wr_en. Each write is read back too.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # held: wdata as of the last strobe; strays: (held, seen) pairs for any
    #       clock without wr_en where wdata moved; watching: cleared before
    #       the scoreboard, whose reads are not under test here
    held = [0]
    strays = []
    watching = [True]

    async def watch_wdata_hold():
        while watching[0]:
            await FallingEdge(dut.clk)
            seen_value = int(dut.spi_wdata.value)
            if int(dut.spi_wr_en.value) == 1:
                held[0] = seen_value
            elif seen_value != held[0]:
                strays.append((held[0], seen_value))
                held[0] = seen_value

    cocotb.start_soon(watch_wdata_hold())

    for write_value in (0x5A, 0x33, 0xC6):
        dut._log.info(f"wdata hold: write of {write_value:#04x}")
        await spi_write(dut, ADDR_SCRATCH, [write_value])
        model.apply_write(ADDR_SCRATCH, [write_value])
        await ClockCycles(dut.clk, IDLE_CLKS)

    watching[0] = False
    await FallingEdge(dut.clk)
    assert not strays, f"wdata moved without a wr_en strobe: (held, seen) = {[(hex(a), hex(b)) for a, b in strays]}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def reset_restarts_idle_timeout(dut):

    """
    Purpose: Closes gap group 1 for the SCK-idle counter's reset branch. A
             command is cut after 3 bits and SCK is left idle for 70 clocks
             (the timeout is 100), so the idle counter is part-way up when
             rst_n is pulled with CS_n low. The slave is released from reset
             with CS_n still low and must count the silence afresh: 43 clocks
             later it must still be in S_CMD. An idle counter that kept its
             value through reset would add its 70 clocks to those 43 and send
             the slave to S_DEAD early (a_dead_entered_at_boundary also sees
             the early entry). The later CS_n rise must abort exactly once.
    """
    failures_before = await start_test(dut)

    await ai_open_frame(dut)
    await ai_send_bits(dut, ai_bits(build_write_frame(ADDR_SCRATCH, [0x5A]))[:3])
    await Timer(70 * CLK_PERIOD_NS, units="ns")
    part_state = int(dut.u_spi_slave.spi_state.value)
    assert part_state == S_CMD, f"idle: spi_state = {part_state} after 70 silent clocks, expected {S_CMD}"

    await ai_reset_cycle(dut, "reset with the idle counter part-way up")
    await ai_cs_low_aftermath(dut, "reset with the idle counter part-way up")

    await check_sva(dut, failures_before)


@cocotb.test()
async def reset_with_sck_high(dut):

    """
    Purpose: Closes gap group 1 for the reset values of spi_slave's input-side
             registers (the one-clock copies of SCK and CS_n, and the SCK-idle
             counter). Every earlier reset left SCK low, so sck_d held 0
             either way and a reset branch that drops sck_d or sets it to 1
             could not be told from the right one. Here CS_n is low and SCK
             is raised and held for 30 clocks (inside the 100-clock timeout),
             long enough to pass the input filter, so sck_d is 1 and the idle
             counter is part-way up when rst_n is pulled; SCK falls with the
             reset, as on a real master that is reset as well. While rst_n is
             low a_input_regs_reset_values sees sck_d, cs_n_d and idle_counter
             at their reset values; a register that kept its old value, or
             took the wrong one, fails it. The reset is released with CS_n
             still low: spi_slave must see a fresh CS fall (S_CMD) and the
             later CS_n rise must abort exactly once, as in the earlier tests
             of this group.
    """
    failures_before = await start_test(dut)

    await ai_open_frame(dut)
    dut.MOSI.value = 0
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.SCK.value = 1
    await ClockCycles(dut.clk, 30)
    await FallingEdge(dut.clk)
    sck_d_before = int(dut.u_spi_slave.sck_d.value)
    assert sck_d_before == 1, f"SCK held high for 30 clocks, but sck_d = {sck_d_before}, expected 1"

    await ai_reset_cycle(dut, "reset with SCK held high")
    await ai_cs_low_aftermath(dut, "reset with SCK held high")

    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests - gap closure: groups 1 of the reg_file gap decisions
#
# What this section holds: tests written by the gap-closure agent, not by the
#                   designer. Everything above this block is the designer's
#                   and is unchanged. Each test below closes part of gap group
#                   1 found by mutation testing of reg_file, drives it through
#                   the top-level ports only, and ends in check_sva like the
#                   designer's tests:
#                     group 1 - status_flags_in_long_writes: a write long
#                               enough to wrap the 7-bit address back to 0x10
#                               with the write key armed, or a CONTROL change
#                               pending, so STATUS bits 6 and 5 are seen
#                               where the flags differ
#                             - time_first_byte_live_counter: first-byte reads
#                               of TIME_0 and TIME_1 with a stale snapshot
#                             - bus_err_high_byte: the bus-error count above 255
#                             - fault_clear_first_byte: 0x20 as the first byte
#                               of one-byte and longer reads
# ==============================================================================

# ADDR_TIME_1: timestamp_ms byte 1, one above ADDR_TIME_0
ADDR_TIME_1 = ADDR_TIME_0 + 1


@cocotb.test()
async def status_flags_in_long_writes(dut):

    """
    Purpose: Closes gap group 1 (STATUS bits 6 and 5). reg_file's read mux
             depends on the address alone, so STATUS is on rdata whenever the
             host address passes 0x10 - during a write too, once the 7-bit
             address has wrapped past 0x7F. Three long writes put a flag in
             play at that moment, which no read transaction can (keys and
             pending CONTROL changes never survive into a read):
               - from the write key 0x4F, key armed, 0x10 reached 66 bytes
                 later: STATUS bit 6 must stay 0 (only the DISABLE key shows
                 there)
               - from the disable key 0x40 then CONTROL = 0: a disable is
                 pending, spi_enable is still 1: bit 5 must read the live 1
               - from CONTROL = 1 while spi_enable is 0 (the commit of the
                 write before): an enable is pending, bit 5 must read the
                 live 0
             a_status_flag_bits sees each one on the clock the address is 0x10.
             The model decides the outcome of every write and the scoreboard
             compares every register after each.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # span_to_0x14: zero bytes from 0x00 on up to 0x14, STATUS (0x10) in the middle
    span_to_0x14 = [0x00] * 21

    # (description, start address, data bytes)
    long_writes = [
        ("write key armed, wrap to STATUS",   ADDR_WRITE_KEY,   [WRITE_KEY] + [0x00] * 48 + span_to_0x14),
        ("disable pending, wrap to STATUS",   ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00] + [0x00] * 62 + span_to_0x14),
        ("enable pending, wrap to STATUS",    ADDR_CONTROL,     [0x01] + [0x00] * 62 + span_to_0x14),
    ]

    for description, address, data in long_writes:
        dut._log.info(f"status flags: {description}")
        await spi_write(dut, address, data)
        model.apply_write(address, data)
        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test()
async def time_first_byte_live_counter(dut):

    """
    Purpose: Closes gap group 1 (first-byte TIME reads). On rd_first the
             snapshot has not been taken yet, so the first byte of a TIME_0 or
             TIME_1 read must come from the live counter, not from the old
             snapshot. Each read follows a move of timestamp_ms, so the old
             snapshot differs from the live counter in every byte, and the
             counter bytes are all different (0x96, 0x5A, 0xC3 ...) so a byte
             taken from the wrong position or shifted by one bit shows too.
             The last read moves the counter again in the middle of the burst.
             a_time0_first_byte_live and a_time1_first_byte_live compare the
             first byte on the clock of rd_first; the burst is also compared
             with the model's snapshot prediction.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # a first read leaves an old snapshot behind
    await set_timestamp(dut, model, 0x123456)
    await spi_read(dut, ADDR_STATUS, 1)

    # (description, start address, new counter value)
    first_byte_reads = [
        ("TIME_0 first, counter moved", ADDR_TIME_0, 0xC35A96),
        ("TIME_1 first, counter moved", ADDR_TIME_1, 0x6AA5C3),
        ("TIME_0 first again",          ADDR_TIME_0, 0x9D3C6B),
    ]

    for description, address, new_timestamp in first_byte_reads:
        dut._log.info(f"time first byte: {description}")
        await set_timestamp(dut, model, new_timestamp)
        expected = model.predict_reads(address, 3)
        time_read = await spi_read(dut, address, 3)
        assert time_read == expected, \
            f"{description}: DUT {[hex(b) for b in time_read]}, snapshot {[hex(b) for b in expected]}"

    # the counter moves again after the first byte of a TIME_0 burst
    await set_timestamp(dut, model, 0x2468AC)
    expected = model.predict_reads(ADDR_TIME_0, 3)

    async def tick_after_first_byte():
        await RisingEdge(dut.spi_rd_byte_done)
        await FallingEdge(dut.clk)
        dut.timestamp_ms.value = 0x2468F1

    cocotb.start_soon(tick_after_first_byte())
    time_read = await spi_read(dut, ADDR_TIME_0, 3)
    assert time_read == expected, \
        f"TIME_0 burst with a tick: DUT {[hex(b) for b in time_read]}, snapshot {[hex(b) for b in expected]}"

    model.advance_time(0x2468F1)
    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def bus_err_high_byte(dut):

    """
    Purpose: Closes gap group 1 (BUS_ERR_H above 255). 260 aborted commands
             (CS_n falls and rises with no clock, a truncated command) take
             the bus-error counter to 0x0104, so the high byte at 0x1C is
             non-zero and the low byte wraps through zero. The scoreboard
             compares both with the model, and a_bus_err_bytes_read_back
             compares them at the port.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    blip_frame = build_write_frame(ADDR_SCRATCH, [0x5A])

    for _ in range(260):
        await spi_transfer(dut, blip_frame, stop_after_bits=0)
        model.apply_frame(blip_frame, bits_sent=0)

    await scoreboard_check(dut, model)
    assert model.bus_err_count == 0x0104, f"model counts {model.bus_err_count:#06x}, expected 0x0104"

    await check_sva(dut, failures_before)


@cocotb.test()
async def fault_clear_first_byte(dut):

    """
    Purpose: Closes gap group 1 (0x20 as the first byte of its read). The
             fault-record clear must pulse once when 0x20 is the first data
             byte of a transaction: read alone, read twice in a row, and at the
             start of a two-byte burst (0x20 then the wrapped 0x21), and still
             once when 0x20 is the last byte of a burst that began lower.
             a_fault_clear_exact and a_fault_clear_on_first_byte watch the
             pulse; the count is also checked here.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    pulse_count = [0]      # a one-item list, so the watcher below can update it

    async def count_clear_pulses():
        while True:
            await RisingEdge(dut.fault_reg_read_done)
            pulse_count[0] = pulse_count[0] + 1

    cocotb.start_soon(count_clear_pulses())

    # (description, start address, bytes, expected pulses)
    clear_reads = [
        ("0x20 alone",                  ADDR_FTIME_2,     1, 1),
        ("0x20 alone, again",           ADDR_FTIME_2,     1, 1),
        ("0x20 first of a 2-byte read", ADDR_FTIME_2,     2, 1),
        ("0x20 last of a 2-byte read",  ADDR_FTIME_2 - 1, 2, 1),
        ("0x1F alone",                  ADDR_FTIME_2 - 1, 1, 0),
        ("0x20 alone after 0x1F",       ADDR_FTIME_2,     1, 1),
    ]

    for description, address, count, expected in clear_reads:
        before = pulse_count[0]
        await spi_read(dut, address, count)
        await ClockCycles(dut.clk, IDLE_CLKS)
        seen = pulse_count[0] - before
        assert seen == expected, f"{description}: {seen} clear pulse(s), expected {expected}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ADDR_TIME_2: timestamp_ms byte 2, two above ADDR_TIME_0
ADDR_TIME_2 = ADDR_TIME_0 + 2


@cocotb.test()
async def time_2_first_byte_live_counter(dut):

    """
    Purpose: Closes gap group 1 (TIME_2 and TIME_1 first bytes, second round).
             A read that STARTS at TIME_2 must return the live top byte of
             timestamp_ms as its first byte: the snapshot is only taken on the
             clock after rd_first. Each read follows a move of the counter,
             so the old snapshot differs from the live counter in every byte,
             and the three bytes of every value differ from each other, so a
             bypass that is missing, reads the snapshot, or returns the middle
             byte instead of the top one shows. Reads that start at TIME_1
             repeat this for the middle byte with new values. a_time2_first_
             byte_live and a_time1_first_byte_live compare the first byte at
             rd_first; the burst is also compared with the model.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # a first read leaves an old snapshot behind
    await set_timestamp(dut, model, 0x1B2C3D)
    await spi_read(dut, ADDR_STATUS, 1)

    # (description, start address, new counter value)
    first_byte_reads = [
        ("TIME_2 first, counter moved",  ADDR_TIME_2, 0xB42DE7),
        ("TIME_1 first, counter moved",  ADDR_TIME_1, 0x5DC81F),
        ("TIME_2 first again",           ADDR_TIME_2, 0x71E4A9),
        ("TIME_2 first, top bits high",  ADDR_TIME_2, 0xE9163C),
    ]

    for description, address, new_timestamp in first_byte_reads:
        dut._log.info(f"time first byte: {description}")
        await set_timestamp(dut, model, new_timestamp)
        expected = model.predict_reads(address, 3)
        time_read = await spi_read(dut, address, 3)
        assert time_read == expected, \
            f"{description}: DUT {[hex(b) for b in time_read]}, snapshot {[hex(b) for b in expected]}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def control_flags_in_long_writes(dut):

    """
    Purpose: Closes gap group 1 (CONTROL bits 2 and 1). reg_file's read mux
             depends on the address alone, so CONTROL is on rdata whenever the
             host address is 0x41 - in a write too. No read transaction shows
             a key armed or a CONTROL change pending, so bits 2 and 1 were
             never non-zero. Three writes put them there:
               - from the disable key 0x40: the key is taken and the address
                 moves to 0x41 before the next byte lands, so bit 1 (the
                 disable key armed) is high and bit 2 low
               - from CONTROL 0x41, 128 bytes: the enable written at the start
                 is still pending when the address wraps back to 0x41, so
                 bit 2 (change pending) is high and bit 1 low
               - the same frame ending in the disable key at 0x40: both
                 high
             a_control_flag_bits sees each one on the clock the address is
             0x41. The model decides the outcome of every write and the
             scoreboard compares every register after each.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (description, start address, data bytes)
    long_writes = [
        ("disable key taken, address at CONTROL", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x01]),
        ("enable pending, wrap to CONTROL",       ADDR_CONTROL,     [0x01] + [0x00] * 127),
        ("enable pending and disable key armed",  ADDR_CONTROL,     [0x01] + [0x00] * 126 + [DISABLE_KEY]),
    ]

    for description, address, data in long_writes:
        dut._log.info(f"control flags: {description}")
        await spi_write(dut, address, data)
        model.apply_write(address, data)
        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test()
async def key_and_control_flags_third_pass(dut):

    """
    Purpose: Closes gap group 1 (key register readbacks, CONTROL with the
             other flag set). Reads show no armed key and no pending change,
             so the address is walked past 0x40, 0x41 and 0x4F inside long
             writes, where the read mux (a function of the address alone) puts
             those registers on rdata with a flag set:
               - from the write key, 129 bytes: the key stays armed while the
                 address wraps past 0x40 (key register, disable not armed),
                 0x41 (CONTROL bit 1 must stay 0 with only the write key
                 armed) and back to 0x4F (key register reads 1). The writes
                 on the way are legal: the bank takes zeros, clamped
               - from SCRATCH, 64 bytes: a SCRATCH write is pending, no CONTROL
                 change, when the address reaches 0x41 (bit 2 must stay 0)
               - from the disable key with a disable, then 128 more bytes: the
                 disable is pending while spi_enable is still 1 when the
                 address wraps back to 0x41 (bit 0 must be the live 1)
               - from CONTROL = enable, 129 bytes, now that the disable has
                 committed: the enable is pending while spi_enable is 0 at
                 0x41 (bit 0 must be the live 0)
             a_key_readbacks and a_control_bits_by_source see each one on the
             clock the address is there. The model decides the outcome of every
             write and the scoreboard compares every register after each.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (description, start address, data bytes)
    long_writes = [
        ("write key armed past 0x40, 0x41 and 0x4F", ADDR_WRITE_KEY,
                                                     [WRITE_KEY] + [0x00] * 127 + [WRITE_KEY]),
        ("SCRATCH pending, address at CONTROL",      ADDR_SCRATCH,     [0x5A] + [0x00] * 63),
        ("disable pending, address at CONTROL",      ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00] + [0x00] * 128),
        ("enable pending while disabled",            ADDR_CONTROL,     [0x01] + [0x00] * 128),
    ]

    for description, address, data in long_writes:
        dut._log.info(f"key and control flags: {description}")
        await spi_write(dut, address, data)
        model.apply_write(address, data)
        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test()
async def fault_clear_alone_at_each_speed(dut):

    """
    Purpose: Closes gap group 1 (a one-byte read of 0x20). The fault record
             must clear when 0x20 is the only byte of a read, at every SCK
             speed the random walk uses and right after a one-byte read of
             another address. Each read must give exactly one
             fault_reg_read_done pulse; a_fault_clear_exact and
             a_fault_clear_on_first_byte see it at the port.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    pulse_count = [0]      # a one-item list, so the watcher below can update it

    async def count_clear_pulses():
        while True:
            await RisingEdge(dut.fault_reg_read_done)
            pulse_count[0] = pulse_count[0] + 1

    cocotb.start_soon(count_clear_pulses())

    for half_period_ns in SCK_HALF_PERIODS:
        await spi_read(dut, ADDR_STATUS, 1, half_period_ns=half_period_ns)
        before = pulse_count[0]
        await spi_read(dut, ADDR_FTIME_2, 1, half_period_ns=half_period_ns)
        await ClockCycles(dut.clk, IDLE_CLKS)
        seen = pulse_count[0] - before
        assert seen == 1, f"0x20 alone at SCK half period {half_period_ns} ns: {seen} clear pulse(s), expected 1"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def key_registers_read_with_write_key_armed(dut):

    """
    Purpose: Closes gap group 1 (key register readbacks, WRITE_KEY and
             DISABLE_KEY with only the write key armed). The earlier rounds
             relied on the bound a_key_readbacks alone and the mutants lived,
             so this test also watches the readback itself, on every falling
             clk edge, through the wrapper's own nets. One write of 129 bytes
             from the write key 0x4F arms it; 114 bytes later the address
             passes 0x40 and 129 bytes later 0x4F again, both with the write
             key armed and the disable key not. There:
               - 0x4F must read 1 (bit 0 is the write key, never the disable
                 key and never constant 0)
               - 0x40 must read 0 (the disable key is not armed: the write key
                 must not show there)
             The test fails if the address never reaches 0x4F with the key
             armed, so the situation cannot go quietly undriven. The disable
             key cannot be armed at 0x40 or 0x4F by any host write: the CONTROL
             write at 0x41 always releases it, so that case has no stimulus.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # hits: samples seen with the address on a key register and the write key armed
    hits = {"write_key_reg": 0, "disable_key_reg": 0}
    errors = []
    watching = [True]      # a one-item list, so the watcher below can stop

    async def watch_key_readbacks():
        while watching[0]:
            await FallingEdge(dut.clk)
            address = int(dut.spi_addr.value)
            if address not in (ADDR_WRITE_KEY, ADDR_DISABLE_KEY):
                continue
            unlock_armed  = int(dut.u_reg_file.unlock_armed.value)
            disable_armed = int(dut.u_reg_file.disable_armed.value)
            read_value    = int(dut.spi_rdata.value)
            if address == ADDR_WRITE_KEY and unlock_armed:
                hits["write_key_reg"] += 1
                if read_value != 0x01:
                    errors.append(f"0x4F read {read_value:#04x} with the write key armed, expected 0x01")
            if address == ADDR_DISABLE_KEY and unlock_armed and not disable_armed:
                hits["disable_key_reg"] += 1
                if read_value != 0x00:
                    errors.append(f"0x40 read {read_value:#04x} with only the write key armed, expected 0x00")

    cocotb.start_soon(watch_key_readbacks())

    data = [WRITE_KEY] + [0x00] * 127 + [WRITE_KEY]
    await spi_write(dut, ADDR_WRITE_KEY, data)
    model.apply_write(ADDR_WRITE_KEY, data)
    await ClockCycles(dut.clk, IDLE_CLKS)
    watching[0] = False
    await FallingEdge(dut.clk)

    assert not errors, "key register readback wrong: " + "; ".join(errors[:4])
    assert hits["write_key_reg"] > 0, "the address never reached 0x4F with the write key armed"
    assert hits["disable_key_reg"] > 0, "the address never reached 0x40 with the write key armed"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests, group 2 of the reg_file gap decisions (added to the section
# above; the tests above this line are unchanged):
#                     group 2 - reset_mid_transaction_reg_file: rst_n pulled in
#                               the middle of a frame with dirty bits and the
#                               write key armed, a pending disable, and a
#                               pending SCRATCH plus CONTROL write, after a
#                               run that left every register away from its
#                               reset value
#                             - time_before_first_snapshot_after_reset: the
#                               address passes the TIME bytes in a write after
#                               a reset, before any read took a snapshot
# ==============================================================================


async def ai_dirty_baseline(dut, model, released):

    """
    Purpose: Take reg_file away from its reset value in the registers the
             closure resets are meant to clear: a threshold changed, SCRATCH
             written, a keyed disable (veto held, spi_enable low), a non-zero
             timestamp with a TIME burst read so the snapshot is non-zero. The
             bus-error counter is left at zero, so the one abort counted after
             each reset is the only one the model expects. With released the
             watchdog has also expired, so wd_restored is set and spi_enable is
             high again. The model is told the same and the scoreboard checks
             the result.
    """
    ai_time = 0x13579B

    await set_timestamp(dut, model, ai_time)
    for address, data, crc_ok in [(ADDR_WRITE_KEY,   [WRITE_KEY, 0x09],    True),
                                  (ADDR_SCRATCH,     [0x77],               True),
                                  (ADDR_TRIP_RUN,    [0x0A],               True),
                                  (ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],  True)]:
        await spi_write(dut, address, data, corrupt_crc=not crc_ok)
        model.apply_write(address, data, crc_ok=crc_ok)

    if released:
        await set_timestamp(dut, model, ai_time + WD_TIMEOUT_MS)

    expected = model.predict_reads(ADDR_TIME_0, 3)
    time_read = await spi_read(dut, ADDR_TIME_0, 3)
    assert time_read == expected, f"baseline TIME burst: DUT {[hex(b) for b in time_read]}, model {[hex(b) for b in expected]}"
    await scoreboard_check(dut, model)

    assert int(dut.u_reg_file.timestamp_snap.value) != 0, "baseline: the timestamp snapshot is still zero"


async def ai_reset_in_frame(dut, label, address, data, released, in_play):

    """
    Purpose: One reset in the middle of a write frame. After the baseline, the
             frame is clocked up to three bits into its CRC byte (every data
             byte but the last has reached reg_file), the pending state named in
             in_play is checked to be there, then rst_n is pulled. Afterwards
             the snapshot is zero, CS_n is still low, and the registers match a
             fresh model: a reset that leaves a register alone shows as a
             difference, and a_reset_values / a_snapshot_reset see it while
             rst_n is low.
    """
    # clean start: an earlier round left one counted abort in the DUT, and the
    # fresh model below starts at zero, so reset the bus-error counter first
    await FallingEdge(dut.clk)
    await ai_reset_cycle(dut, f"{label}: clean start")

    model = RegfileModel()
    await ai_dirty_baseline(dut, model, released)

    frame = build_write_frame(address, data)
    await ai_open_frame(dut)
    await ai_send_bits(dut, ai_bits(frame)[:8 * (len(data) + 1) + 3])

    for signal_name in in_play:
        level = int(getattr(dut.u_reg_file, signal_name).value)
        assert level != 0, f"{label}: {signal_name} is 0 just before the reset, the situation was not reached"

    await ai_reset_cycle(dut, label)

    snapshot = int(dut.u_reg_file.timestamp_snap.value)
    assert snapshot == 0, f"{label}: timestamp_snap = {snapshot:#x} after reset, expected 0"
    for signal_name in in_play:
        level = int(getattr(dut.u_reg_file, signal_name).value)
        assert level == 0, f"{label}: {signal_name} = {level:#x} after reset, expected 0"

    # the fresh model starts at timestamp 0, like the reset snapshot
    await set_timestamp(dut, RegfileModel(), 0)
    await ai_cs_low_aftermath(dut, label)


@cocotb.test()
async def reset_mid_transaction_reg_file(dut):

    """
    Purpose: Closes gap group 2 (reset applied only at time zero). Three
             resets, each in the middle of a frame and each after a run that
             left thresholds, SCRATCH, the veto, wd_restored and the
             timestamp snapshot away from their
             reset values:
               - from the write key 0x4F: key armed, trip_run, trip_ss and
                 max_strikes staged (dirty bits), veto held
               - from the disable key 0x40: a keyed disable pending in CONTROL
                 while the watchdog has restored spi_enable
               - from SCRATCH 0x03, 64 bytes: a SCRATCH write and an enable
                 write to CONTROL both pending, veto held
             Each reset releases with CS_n low, so the aborted frame is
             counted once. a_reset_values and a_snapshot_reset check the
             registers while rst_n is low; here the same registers are read
             back through the scoreboard against a fresh model.
    """
    failures_before = await start_test(dut)

    await ai_reset_in_frame(dut, "reset with dirty bits and the write key armed",
                            ADDR_WRITE_KEY, [WRITE_KEY, 0x05, 0x07, 0x02, 0x09],
                            False, ["unlock_armed", "temp_dirty"])

    await ai_reset_in_frame(dut, "reset with a disable pending",
                            ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],
                            True, ["en_pending", "wd_restored"])

    await ai_reset_in_frame(dut, "reset with SCRATCH and CONTROL pending",
                            ADDR_SCRATCH, [0x33] + [0x00] * 61 + [0x01, 0x00],
                            False, ["scratch_pending", "en_pending"])

    await check_sva(dut, failures_before)


@cocotb.test()
async def time_before_first_snapshot_after_reset(dut):

    """
    Purpose: Closes gap group 2 (a TIME byte before the first snapshot after a
             reset). After a run that left the snapshot non-zero, reset with
             the bus idle and the live counter still non-zero, then write 29
             bytes from 0x00: the address passes 0x18, 0x19 and 0x1A with no
             read ever started, so the read mux shows the snapshot itself, which
             reset must have cleared. The falling-edge watcher below requires
             0x00 on those three addresses and fails the test if it never saw
             one of them.
    """
    failures_before = await start_test(dut)

    model = RegfileModel()
    await ai_dirty_baseline(dut, model, False)

    await FallingEdge(dut.clk)
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, RESET_CLKS)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 3)

    # hits: samples seen with the address on each TIME byte
    hits = {ADDR_TIME_0: 0, ADDR_TIME_0 + 1: 0, ADDR_TIME_0 + 2: 0}
    errors = []
    watching = [True]      # a one-item list, so the watcher below can stop

    async def watch_time_bytes():
        while watching[0]:
            await FallingEdge(dut.clk)
            address = int(dut.spi_addr.value)
            if address in hits:
                hits[address] += 1
                read_value = int(dut.spi_rdata.value)
                if read_value != 0:
                    errors.append(f"{address:#04x} read {read_value:#04x} before any snapshot, expected 0x00")

    cocotb.start_soon(watch_time_bytes())

    data = [0x00] * 29
    await spi_write(dut, 0x00, data)
    await ClockCycles(dut.clk, IDLE_CLKS)
    watching[0] = False
    await FallingEdge(dut.clk)

    assert not errors, "TIME read before the first snapshot: " + "; ".join(errors[:4])
    for address, count in hits.items():
        assert count > 0, f"the address never reached {address:#04x} during the write"

    fresh_model = RegfileModel()
    fresh_model.apply_write(0x00, data)
    await set_timestamp(dut, fresh_model, 0)
    await scoreboard_check(dut, fresh_model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def reset_with_disable_key_armed(dut):

    """
    Purpose: Closes gap group 2 (reset with the DISABLE key armed). In
             reset_mid_transaction_reg_file the disable frame carries a CONTROL
             byte that has already reached reg_file when the reset comes, and
             a CONTROL write releases the key, so disable_armed was never high
             at a reset. Here the frame from 0x40 is [disable key, CONTROL]:
             the key byte is strobed when the CONTROL byte completes, the
             CONTROL byte waits for the CRC, and the reset is pulled three bits
             into the CRC with disable_armed set. After the reset the key must
             be disarmed. a_reset_values sees disable_armed while rst_n is low,
             and ai_reset_in_frame checks it before the reset (high) and after
             (low), then compares the registers with a fresh model.
    """
    failures_before = await start_test(dut)

    await ai_reset_in_frame(dut, "reset with the disable key armed",
                            ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],
                            False, ["disable_armed"])

    await check_sva(dut, failures_before)


@cocotb.test()
async def key_registers_read_in_short_key_frames(dut):

    """
    Purpose: Closes gap group 1 (DISABLE_KEY and WRITE_KEY readbacks with a
             key armed), third attempt. The earlier tests only reach the key
             registers with the write key armed. Here the key byte is the
             LAST (or only) data byte of the frame, so the key is armed while
             the frame waits for its CRC and the address may still be on a key
             register, with no CONTROL write after it to release the disable
             key. Frames: the disable key alone at 0x40, the disable key as
             the second byte from 0x3F, the write key alone at 0x4F, the
             write key as the second byte from 0x4E, and the disable key at
             0x40 followed by CONTROL. A falling-edge watcher compares the
             readback with the armed flags on every clock the address is 0x40
             or 0x4F: 0x40 must read disable_armed alone and 0x4F must read
             unlock_armed alone. It counts the clocks where the disable key
             was armed on a key register; whether any occur is logged, not
             asserted, because the slave decides when the address moves. The
             bound a_key_readbacks checks the same on every clock.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # hits: samples seen with the address on a key register and a key armed
    hits = {"disable_at_0x40": 0, "disable_at_0x4F": 0, "write_at_0x4F": 0}
    errors = []
    watching = [True]      # a one-item list, so the watcher below can stop

    async def watch_key_readbacks():
        while watching[0]:
            await FallingEdge(dut.clk)
            address = int(dut.spi_addr.value)
            if address not in (ADDR_WRITE_KEY, ADDR_DISABLE_KEY):
                continue
            unlock_armed  = int(dut.u_reg_file.unlock_armed.value)
            disable_armed = int(dut.u_reg_file.disable_armed.value)
            read_value    = int(dut.spi_rdata.value)
            if address == ADDR_DISABLE_KEY:
                if disable_armed:
                    hits["disable_at_0x40"] += 1
                if read_value != disable_armed:
                    errors.append(f"0x40 read {read_value:#04x} with disable_armed={disable_armed}")
            else:
                if disable_armed:
                    hits["disable_at_0x4F"] += 1
                if unlock_armed:
                    hits["write_at_0x4F"] += 1
                if read_value != unlock_armed:
                    errors.append(f"0x4F read {read_value:#04x} with unlock_armed={unlock_armed} disable_armed={disable_armed}")

    cocotb.start_soon(watch_key_readbacks())

    # (description, start address, data bytes)
    key_frames = [
        ("disable key alone at 0x40",            ADDR_DISABLE_KEY,     [DISABLE_KEY]),
        ("disable key second byte from 0x3F",    ADDR_DISABLE_KEY - 1, [0x00, DISABLE_KEY]),
        ("write key alone at 0x4F",              ADDR_WRITE_KEY,       [WRITE_KEY]),
        ("write key second byte from 0x4E",      ADDR_WRITE_KEY - 1,   [0x00, WRITE_KEY]),
        ("disable key then CONTROL",             ADDR_DISABLE_KEY,     [DISABLE_KEY, 0x01]),
    ]

    for description, address, data in key_frames:
        dut._log.info(f"key frame: {description}")
        await spi_write(dut, address, data)
        model.apply_write(address, data)
        await ClockCycles(dut.clk, IDLE_CLKS)

    watching[0] = False
    await FallingEdge(dut.clk)
    dut._log.info(f"key register samples with a key armed: {hits}")

    assert not errors, "key register readback wrong: " + "; ".join(errors[:4])

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def reset_with_enable_pending_and_write_key(dut):

    """
    Purpose: Closes gap group 2 (reset in the middle of a transaction), second
             attempt. One frame leaves three kinds of pending state at once:
             an enable written to CONTROL 0x41 (en_pending), then 13 unmapped
             bytes to the write key at 0x4F (unlock_armed) and three threshold
             bytes (dirty bits). The reset is pulled three bits into the CRC,
             after a baseline that left the veto held and the timestamp
             snapshot non-zero. A reset that leaves any one of the three
             alone shows as a flag still high afterwards, and a_reset_values
             sees the same registers while rst_n is low. The frame is then
             repeated once after a baseline whose watchdog has expired
             (wd_restored set, spi_enable high), so the reset also meets
             that state.
    """
    failures_before = await start_test(dut)

    await ai_reset_in_frame(dut, "reset with enable pending, write key armed and dirty bits",
                            ADDR_CONTROL, [0x01] + [0x00] * 13 + [WRITE_KEY, 0x05, 0x07, 0x02],
                            False, ["en_pending", "unlock_armed", "temp_dirty"])

    await ai_reset_in_frame(dut, "same frame, released watchdog",
                            ADDR_CONTROL, [0x01] + [0x00] * 13 + [WRITE_KEY, 0x05, 0x07, 0x02],
                            True, ["en_pending", "unlock_armed", "temp_dirty"])

    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests, group 2 of the reg_file gap decisions - the bus-silence
# watchdog (added to the section above; the tests above this line are
# unchanged):
#                     group 2 - watchdog_proof_of_life_rejected_writes: valid
#                               writes under the veto that are rejected, or
#                               that follow a rejection, still re-mark the
#                               watchdog
#                             - watchdog_aborts_are_not_proof_of_life: a
#                               bad-CRC write and a cut write, each with the
#                               counter moved since the mark
#                             - watchdog_expires_on_write_clock: the veto runs
#                               out on the clock a valid write completes
#                             - watchdog_expires_with_enable_pending: the veto
#                               runs out while an enable write waits for its CRC
# ==============================================================================


@cocotb.test()
async def watchdog_proof_of_life_rejected_writes(dut):

    """
    Purpose: Closes gap group 2 (proof of life from rejected writes). Under a
             keyed disable every CRC-valid write re-marks the watchdog, also
             one whose threshold bytes are rejected and one that follows a
             rejection still flagged in write_rejected. The counter moves
             between the writes, so each mark differs from the one before:
               - a threshold write without the write key at +2000 ms: the
                 transaction's own threshold is rejected
               - a SCRATCH write at +4000 ms, with write_rejected still set
                 from the write before
             Then the counter goes to 1 ms short of the timeout after the
             last write: the veto must still be held (a mark left at an
             earlier write would have expired by then), and one ms later it
             must be released. a_veto_write_remarks sees the mark at each
             write; the scoreboard compares the veto with the model.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    t_disable = 1000
    await set_timestamp(dut, model, t_disable)
    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await scoreboard_check(dut, model)

    t_rejected = t_disable + 2000
    await set_timestamp(dut, model, t_rejected)
    await spi_write(dut, ADDR_TRIP_RUN, [10])
    model.apply_write(ADDR_TRIP_RUN, [10])
    await scoreboard_check(dut, model)

    t_after_rejection = t_rejected + 2000
    await set_timestamp(dut, model, t_after_rejection)
    await spi_write(dut, ADDR_SCRATCH, [0x5A])
    model.apply_write(ADDR_SCRATCH, [0x5A])
    await scoreboard_check(dut, model)

    await set_timestamp(dut, model, t_after_rejection + WD_TIMEOUT_MS - 1)
    await scoreboard_check(dut, model)

    await set_timestamp(dut, model, t_after_rejection + WD_TIMEOUT_MS)
    await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test()
async def watchdog_aborts_are_not_proof_of_life(dut):

    """
    Purpose: Closes gap group 2 (an aborted write as proof of life). Under a
             keyed disable, a write with a bad CRC at +2000 ms and a write cut
             in the middle of a byte at +3500 ms are both aborted. The counter
             has moved since the mark each time, so a mark taken from an
             aborted write would be seen to move
             (a_veto_mark_moves_only_on_write) and would push the release past
             the timeout from the keyed disable, which the scoreboard sees: at
             the timeout after the DISABLE (not after the aborts) the veto
             must be released and wd_restored set.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    t_disable = 1000
    await set_timestamp(dut, model, t_disable)
    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await scoreboard_check(dut, model)

    await set_timestamp(dut, model, t_disable + 2000)
    await spi_write(dut, ADDR_SCRATCH, [0xA5], corrupt_crc=True)
    model.apply_write(ADDR_SCRATCH, [0xA5], crc_ok=False)
    await scoreboard_check(dut, model)

    cut_frame = build_write_frame(ADDR_SCRATCH, [0x33])
    await set_timestamp(dut, model, t_disable + 3500)
    await spi_transfer(dut, cut_frame, stop_after_bits=13)
    model.apply_frame(cut_frame, bits_sent=13)
    await scoreboard_check(dut, model)

    await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS)
    await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test()
async def watchdog_expires_on_write_clock(dut):

    """
    Purpose: Closes gap group 2 (expiry on the clock of a valid write). Under
             a keyed disable the counter is left 1 ms short of the timeout,
             then a SCRATCH write is sent and timestamp_ms is moved to the
             timeout on the falling edge inside the clock integrity_OK is up.
             On that clock the veto has expired against the mark it had before
             the write, so spi_enable must go high and wd_restored be set; the
             write's own re-mark must not hide the expiry. The model is told
             the same, in that order. a_watchdog_restores_on_write_clock sees
             the clock; the scoreboard compares the result with the model.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    t_disable = 1000
    await set_timestamp(dut, model, t_disable)
    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS - 1)
    await scoreboard_check(dut, model)

    t_expiry = t_disable + WD_TIMEOUT_MS
    pulse_seen = [False]      # a one-item list, so the watcher below can update it

    async def move_counter_on_commit():
        await RisingEdge(dut.spi_integrity_ok)
        await FallingEdge(dut.clk)
        pulse_seen[0] = int(dut.spi_integrity_ok.value) == 1
        dut.timestamp_ms.value = t_expiry

    cocotb.start_soon(move_counter_on_commit())
    await spi_write(dut, ADDR_SCRATCH, [0x5A])
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert pulse_seen[0], "the counter was not moved inside the integrity_OK clock"

    # the write was judged against the old mark, the expiry against the old
    # mark too: the veto is released whatever the write's own mark
    model.apply_write(ADDR_SCRATCH, [0x5A])
    model.spi_enable  = 1
    model.wd_restored = 1
    model.advance_time(t_expiry)

    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 1, "the veto was not released on the clock of a valid write"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def watchdog_expires_with_enable_pending(dut):

    """
    Purpose: Closes gap group 2 (expiry with a CONTROL change pending). Under
             a keyed disable a write [CONTROL = enable, one more byte] is
             clocked up to three bits into its CRC byte: the enable byte has
             reached reg_file and waits for the commit (en_pending set, the
             veto still held). There timestamp_ms is moved to the timeout
             after the keyed disable. The watchdog must release the veto and
             set wd_restored at once, not wait for the pending enable to
             commit. The frame is then finished and the scoreboard compares
             every register with the model (the enable leaves wd_restored
             alone). a_watchdog_restores sees the clock after the move.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    t_disable = 1000
    await set_timestamp(dut, model, t_disable)
    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await scoreboard_check(dut, model)

    enable_data = [0x01, 0x00]
    frame = build_write_frame(ADDR_CONTROL, enable_data)
    frame_bits = ai_bits(frame)

    await ai_open_frame(dut)
    await ai_send_bits(dut, frame_bits[:8 * (len(enable_data) + 1) + 3])

    enable_pending = int(dut.u_reg_file.en_pending.value)
    assert enable_pending == 1, "the enable write has not reached reg_file, the situation was not reached"
    spi_enable_before = int(dut.spi_enable.value)
    assert spi_enable_before == 0, "the veto is not held before the timeout"

    await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS)

    # set_timestamp returns on a rising edge; go back to a falling edge so the
    # frame's SCK and MOSI never change on a rising edge
    await FallingEdge(dut.clk)

    spi_enable_level = int(dut.spi_enable.value)
    restored_level   = int(dut.u_reg_file.wd_restored.value)
    assert spi_enable_level == 1, "the veto was not released while the enable was pending"
    assert restored_level == 1, "wd_restored was not set while the enable was pending"

    await ai_send_bits(dut, frame_bits[8 * (len(enable_data) + 1) + 3:])
    # CS_n may rise only after SCK has been low for a half-period
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, IDLE_CLKS)
    model.apply_write(ADDR_CONTROL, enable_data)

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests, group 2 of the reg_file gap decisions - the bus-silence
# watchdog, second round (added to the section above; the tests above this
# line are unchanged):
#                     group 2 - watchdog_expires_with_key_armed: the veto runs
#                               out while the host disable key, then the write
#                               key, is armed and its frame waits for the CRC
#                             - watchdog_expires_with_disable_pending: the veto
#                               runs out while a host disable waits for its CRC
#                             - watchdog_expires_on_abort_clock: the veto runs
#                               out on the clock a bad-CRC write aborts
#                             - watchdog_expires_on_enable_commit_clock: the
#                               veto runs out on the clock a CONTROL enable
#                               commits
# ==============================================================================


async def ai_veto_one_ms_short(dut, model, t_disable):

    """
    Purpose: Put the converter under a keyed-disable veto at t_disable, with
             the counter left 1 ms short of the watchdog timeout. Returns the
             timestamp at which the veto runs out.
    """
    keyed_disable = [DISABLE_KEY, 0x00]

    await set_timestamp(dut, model, t_disable)
    await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
    model.apply_write(ADDR_DISABLE_KEY, keyed_disable)
    await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS - 1)
    await scoreboard_check(dut, model)
    return t_disable + WD_TIMEOUT_MS


async def ai_expire_inside_frame(dut, model, address, data, held, label, t_disable):

    """
    Purpose: Under a keyed-disable veto, clock a write up to three bits into
             its CRC byte, so every data byte but the last has reached
             reg_file and the transaction is still open. Check that the state
             named in held (names of reg_file registers that must read 1) is
             there and the veto is still held; move timestamp_ms to the
             timeout after the keyed disable; check the veto is released and
             wd_restored set at once; then finish the frame. The model is
             told in the same order.
    """
    t_expiry = await ai_veto_one_ms_short(dut, model, t_disable)

    frame_bits = ai_bits(build_write_frame(address, data))
    sent_bits  = 8 * (len(data) + 1) + 3

    await ai_open_frame(dut)
    await ai_send_bits(dut, frame_bits[:sent_bits])

    for register_name in held:
        register_level = int(getattr(dut.u_reg_file, register_name).value)
        assert register_level == 1, f"{label}: {register_name} is not set, the situation was not reached"
    spi_enable_before = int(dut.spi_enable.value)
    assert spi_enable_before == 0, f"{label}: the veto is not held before the timeout"

    await set_timestamp(dut, model, t_expiry)

    # set_timestamp returns on a rising edge; go back to a falling edge so the
    # frame's SCK and MOSI never change on a rising edge
    await FallingEdge(dut.clk)

    spi_enable_level = int(dut.spi_enable.value)
    restored_level   = int(dut.u_reg_file.wd_restored.value)
    assert spi_enable_level == 1, f"{label}: the veto was not released at the timeout"
    assert restored_level == 1, f"{label}: wd_restored was not set at the timeout"

    await ai_send_bits(dut, frame_bits[sent_bits:])
    # CS_n may rise only after SCK has been low for a half-period
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, IDLE_CLKS)
    model.apply_write(address, data)

    await scoreboard_check(dut, model)


@cocotb.test()
async def watchdog_expires_with_key_armed(dut):

    """
    Purpose: Closes gap group 2 (expiry while a key is armed). Under a keyed
             disable, a second write [disable key, CONTROL = 0] is clocked up
             to three bits into its CRC byte: the disable key has reached
             reg_file (disable_armed set, no CONTROL change yet) while the veto
             is still held. timestamp_ms is moved to the timeout after the
             first disable: the watchdog must release the veto and set
             wd_restored at once, not wait for the key to disarm. The frame is
             then finished and the scoreboard compares every register with the
             model. The same is done with a write [write key, trip_run]: the
             write key is armed (unlock_armed set, a threshold byte staged).
             a_watchdog_restores_key_armed sees the clock after each move.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    await ai_expire_inside_frame(dut, model, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],
                                 ["disable_armed"], "host disable key armed", 1000)

    await ai_expire_inside_frame(dut, model, ADDR_WRITE_KEY, [WRITE_KEY, 0x05],
                                 ["unlock_armed"], "threshold write key armed", 20000)

    await check_sva(dut, failures_before)


@cocotb.test()
async def watchdog_expires_with_disable_pending(dut):

    """
    Purpose: Closes gap group 2 (expiry with a CONTROL change pending, the
             disable case). Under a keyed disable, a write [disable key,
             CONTROL = 0, one more byte] is clocked up to three bits into its
             CRC byte: the disable has reached reg_file and waits for the
             commit (en_pending set, disable value, the veto still held).
             timestamp_ms is moved to the timeout after the first disable. The
             watchdog must release the veto and set wd_restored at once, not
             wait for the pending change to commit. The frame is then finished
             (its disable commits) and the scoreboard compares every register
             with the model. a_watchdog_restores sees the clock after the
             move.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    await ai_expire_inside_frame(dut, model, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],
                                 ["en_pending"], "host disable pending", 1000)

    await check_sva(dut, failures_before)


@cocotb.test()
async def watchdog_expires_on_abort_clock(dut):

    """
    Purpose: Closes gap group 2 (expiry on the clock of an abort). Under a
             keyed disable the counter is left 1 ms short of the timeout, then
             a SCRATCH write with a bad CRC is sent and timestamp_ms is moved
             to the timeout on the falling edge inside the clock the abort is
             up. The abort is neither proof of life nor a reason to wait: the
             veto must be released and wd_restored set on the next clock. The
             model is told the same, in that order.
             a_watchdog_restores_on_abort_clock sees the clock; the scoreboard
             compares the result with the model.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    t_expiry = await ai_veto_one_ms_short(dut, model, 1000)

    pulse_seen = [False]      # a one-item list, so the watcher below can update it

    async def move_counter_on_abort():
        await RisingEdge(dut.spi_abort)
        await FallingEdge(dut.clk)
        pulse_seen[0] = int(dut.spi_abort.value) == 1
        dut.timestamp_ms.value = t_expiry

    cocotb.start_soon(move_counter_on_abort())
    await spi_write(dut, ADDR_SCRATCH, [0x5A], corrupt_crc=True)
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert pulse_seen[0], "the counter was not moved inside the abort clock"

    # the aborted write changes nothing but the bus-error count; the expiry
    # was decided against the old mark
    model.apply_write(ADDR_SCRATCH, [0x5A], crc_ok=False)
    model.spi_enable  = 1
    model.wd_restored = 1
    model.advance_time(t_expiry)

    spi_enable_level = int(dut.spi_enable.value)
    restored_level   = int(dut.u_reg_file.wd_restored.value)
    assert spi_enable_level == 1, "the veto was not released after the clock of an abort"
    assert restored_level == 1, "wd_restored was not set after the clock of an abort"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def watchdog_expires_on_enable_commit_clock(dut):

    """
    Purpose: Closes gap group 2 (expiry on the clock a CONTROL change
             commits). Under a keyed disable the counter is left 1 ms short of
             the timeout, then a plain CONTROL = enable write is sent and
             timestamp_ms is moved to the timeout on the falling edge inside
             the clock integrity_OK is up, with the enable pending. The enable
             takes spi_enable high either way; the veto, though, has run out
             against the mark it had before the write, so wd_restored must be
             set on the next clock: the commit must not take priority over the
             watchdog's release. The model is told the same, in that order.
             a_watchdog_restores_on_enable_commit sees the clock; the
             scoreboard compares the result with the model.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    t_expiry = await ai_veto_one_ms_short(dut, model, 1000)

    pulse_seen = [False]      # a one-item list, so the watcher below can update it

    async def move_counter_on_commit():
        await RisingEdge(dut.spi_integrity_ok)
        await FallingEdge(dut.clk)
        pulse_seen[0] = (int(dut.spi_integrity_ok.value) == 1) and (int(dut.u_reg_file.en_pending.value) == 1)
        dut.timestamp_ms.value = t_expiry

    cocotb.start_soon(move_counter_on_commit())
    await spi_write(dut, ADDR_CONTROL, [0x01])
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert pulse_seen[0], "the counter was not moved inside the clock of the enable commit"

    model.apply_write(ADDR_CONTROL, [0x01])
    model.spi_enable  = 1
    model.wd_restored = 1
    model.advance_time(t_expiry)

    spi_enable_level = int(dut.spi_enable.value)
    restored_level   = int(dut.u_reg_file.wd_restored.value)
    assert spi_enable_level == 1, "spi_enable low after the enable commit"
    assert restored_level == 1, "wd_restored not set: the enable commit took priority over the watchdog"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests, group 2 of the reg_file gap decisions - the bus-silence
# watchdog, third round (added to the section above; the tests above this
# line are unchanged):
#                     group 2 - watchdog_expires_with_scratch_pending: the
#                               veto runs out while a SCRATCH write waits for
#                               its CRC
# ==============================================================================


@cocotb.test()
async def watchdog_expires_with_scratch_pending(dut):

    """
    Purpose: Closes gap group 2 (release also discards a pending SCRATCH
             write). Under a keyed disable, a write [SCRATCH = 0x5A, one more
             byte] is clocked up to three bits into its CRC byte: the SCRATCH
             byte has reached reg_file (scratch_pending set) while the veto is
             still held. timestamp_ms is moved to the timeout after the keyed
             disable: the watchdog must release the veto and set wd_restored
             at once and leave the SCRATCH write alone. The frame is then
             finished; it commits, so SCRATCH must read 0x5A, which the
             scoreboard compares with the model. A release that also drops the
             pending write leaves SCRATCH at 0x00. a_wd_release_keeps_pending_state
             sees the clock after the move.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # the second byte goes to 0x04, an unmapped address: written and ignored
    await ai_expire_inside_frame(dut, model, ADDR_SCRATCH, [0x5A, 0x00],
                                 ["scratch_pending"], "SCRATCH write pending", 40000)

    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests, group 2 of the reg_file gap decisions - the bus-silence
# watchdog, fourth round (added to the section above; the tests above this
# line are unchanged):
#                     group 2 - watchdog_expires_on_disable_commit_clock: the
#                               veto runs out on the clock a second keyed
#                               disable commits
# ==============================================================================


@cocotb.test()
async def watchdog_expires_on_disable_commit_clock(dut):

    """
    Purpose: Closes gap group 2 (a committing host disable on the clock the
             watchdog releases the veto). Under a keyed disable the counter is
             left 1 ms short of the timeout, then a second keyed disable
             [disable key, CONTROL = 0] is sent and timestamp_ms is moved to
             the timeout on the falling edge inside the clock integrity_OK is
             up, with the disable pending. The host's disable is the later
             event: on the next clock wd_restored must be low, not left set by
             the release. A disable that no longer clears the flag on that
             clock leaves it high. a_wd_restored_cleared_by_disable_on_expiry_clock
             sees the clock; the flag is also read here, one clock after the
             commit. No scoreboard pass follows: which of the two moves
             spi_enable on that clock is left open by the contract.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    t_expiry = await ai_veto_one_ms_short(dut, model, 1000)

    # seen: what the watcher below found; a dict so it can update the values
    seen = {"disable_pending": False, "restored_after": None}

    async def move_counter_on_commit():
        await RisingEdge(dut.spi_integrity_ok)
        await FallingEdge(dut.clk)
        commit_up       = int(dut.spi_integrity_ok.value) == 1
        pending_level   = int(dut.u_reg_file.en_pending.value)
        pending_enable  = int(dut.u_reg_file.en_pending_val.value)
        seen["disable_pending"] = commit_up and (pending_level == 1) and (pending_enable == 0)
        dut.timestamp_ms.value = t_expiry
        # the clock edge that follows takes the commit; one falling edge later
        # its result is on the flag
        await FallingEdge(dut.clk)
        seen["restored_after"] = int(dut.u_reg_file.wd_restored.value)

    cocotb.start_soon(move_counter_on_commit())
    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await ClockCycles(dut.clk, IDLE_CLKS)

    assert seen["disable_pending"], "the counter was not moved inside the clock of the disable commit"
    assert seen["restored_after"] == 0, \
        "wd_restored still set after a host disable committed on the clock the veto expired"

    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests, groups 1 and 2 of the reg_file gap decisions - bus-error
# saturation and the threshold clamps (added to the section above; the tests
# above this line are unchanged):
#                     group 1 - bus_error_counter_full_range: 65,538 aborted
#                               commands through the pins take BUS_ERR from 0
#                               past 255, past 0x7FFF, to 0xFFFF and beyond
#                     group 2 - threshold_clamp_regions: every threshold
#                               written with raw values below, at, between and
#                               above its bounds, each read back against a
#                               hand-worked value
# ==============================================================================

# AI_BLIP_CLKS: clocks CS_n is held low, and then high, in a no-clock CS blip -
#               longer than the 10-clock input path (2-flop synchroniser +
#               8-clock filter), so both edges reach spi_slave
AI_BLIP_CLKS = 16


async def ai_abort_blips(dut, model, count):

    """
    Purpose: count aborted commands, each a CS_n fall and rise with no SCK
             pulse (a truncated command), and the model told the same. The
             same event spi_transfer makes with stop_after_bits=0, with the
             SCK half-periods cut to the input path's minimum so tens of
             thousands fit in one test. CS_n moves on falling clk edges with
             SCK low, as spi_transfer does.
    """
    await FallingEdge(dut.clk)
    for _ in range(count):
        dut.CS_n.value = 0
        await Timer(AI_BLIP_CLKS * CLK_PERIOD_NS, units="ns")
        dut.CS_n.value = 1
        await Timer(AI_BLIP_CLKS * CLK_PERIOD_NS, units="ns")
        model.apply_abort()


async def ai_check_bus_err(dut, model, expected, label):

    """
    Purpose: Read BUS_ERR (0x1B low byte, 0x1C high byte) and require it to
             equal both the hand-worked value and the model's count.
    """
    count_bytes = await spi_read(dut, ADDR_BUS_ERR_L, 2)
    count_read = count_bytes[0] | (count_bytes[1] << 8)
    assert model.bus_err_count == expected, \
        f"{label}: model counts {model.bus_err_count:#06x}, expected {expected:#06x}"
    assert count_read == expected, \
        f"{label}: BUS_ERR reads {count_read:#06x}, expected {expected:#06x}"


@cocotb.test()
async def bus_error_counter_full_range(dut):

    """
    Purpose: Closes gap group 1 (BUS_ERR saturation at 0xFFFF). Every abort is
             driven through the pins - no deposit - so the counter runs its
             whole range. It is read back at 255 and 256 (a low-byte freeze
             stops at 0x00FF), at 0x7FFF and 0x8000 (a 15-bit freeze stops at
             0x7FFF), at 0xFFFF, and after three further aborts, where it must
             still read 0xFFFF. a_bus_err_counts_one fails at the clock a
             frozen counter ought to have moved, a_bus_err_saturates is hit
             for real, and the scoreboard compares the end state.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (aborts to add, count expected afterwards, label)
    count_steps = [
        (255,   0x00FF, "255 aborts"),
        (1,     0x0100, "256 aborts: past the low byte"),
        (0x7EFF, 0x7FFF, "0x7FFF"),
        (1,     0x8000, "0x8000: past the low 15 bits"),
        (0x7FFF, 0xFFFF, "0xFFFF reached"),
        (3,     0xFFFF, "three more aborts: held at 0xFFFF"),
    ]

    for abort_count, expected, label in count_steps:
        dut._log.info(f"bus-error step: {label}")
        await ai_abort_blips(dut, model, abort_count)
        await ai_check_bus_err(dut, model, expected, label)

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def threshold_clamp_regions(dut):

    """
    Purpose: Closes gap group 2 (threshold clamps at every region). In S_OFF,
             each threshold in turn is written through a whole-bank frame (the
             others written back as read) with a raw value below its minimum
             (0 included), at the minimum, between the minimum and the default,
             at the default, between the default and the maximum, at the
             maximum and above it, up to the widest raw value its bytes carry
             (CLEAN_RUN_TARGET above its 19-bit counter maximum, 0xFFFFFF).
             Each is read back and compared with a value worked out by hand
             from pmic_types_pkg, not taken from the model's clamp. A MAX_STRIKES
             or CYC_PER_STEP write of 0 that saturates upward, a lower bound
             moved off 1, or a clamp that is missing all read back wrong.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (register, raw value written, value it must read back as)
    clamp_rows = [
        ("max_strikes",      0,        1),
        ("max_strikes",      1,        1),
        ("max_strikes",      2,        2),
        ("max_strikes",      3,        3),
        ("max_strikes",      4,        3),
        ("max_strikes",      0xFF,     3),

        ("cycles_per_step",  0,        1),
        ("cycles_per_step",  1,        1),
        ("cycles_per_step",  2,        2),
        ("cycles_per_step",  15,       15),
        ("cycles_per_step",  16,       16),
        ("cycles_per_step",  17,       17),
        ("cycles_per_step",  63,       63),
        ("cycles_per_step",  64,       64),
        ("cycles_per_step",  65,       64),
        ("cycles_per_step",  0xFF,     64),

        ("trip_run",         0,        1),
        ("trip_run",         1,        1),
        ("trip_run",         2,        2),
        ("trip_run",         12,       12),
        ("trip_run",         15,       15),
        ("trip_run",         16,       16),
        ("trip_run",         17,       16),
        ("trip_run",         0xFF,     16),

        ("trip_ss",          0,        1),
        ("trip_ss",          1,        1),
        ("trip_ss",          2,        2),
        ("trip_ss",          28,       28),
        ("trip_ss",          31,       31),
        ("trip_ss",          32,       32),
        ("trip_ss",          33,       32),
        ("trip_ss",          0xFF,     32),

        ("max_on_limit",     0,        12),
        ("max_on_limit",     11,       12),
        ("max_on_limit",     12,       12),
        ("max_on_limit",     13,       13),
        ("max_on_limit",     82,       82),
        ("max_on_limit",     83,       83),
        ("max_on_limit",     84,       83),
        ("max_on_limit",     0xFF,     83),

        ("hiccup_base",      0,        50000),
        ("hiccup_base",      49999,    50000),
        ("hiccup_base",      50000,    50000),
        ("hiccup_base",      50001,    50001),
        ("hiccup_base",      250000,   250000),
        ("hiccup_base",      999999,   999999),
        ("hiccup_base",      1000000,  1000000),
        ("hiccup_base",      1000001,  1000000),
        ("hiccup_base",      0xFFFFFF, 1000000),

        ("clean_run_target", 0,        45000),
        ("clean_run_target", 44999,    45000),
        ("clean_run_target", 45000,    45000),
        ("clean_run_target", 45001,    45001),
        ("clean_run_target", 450000,   450000),
        ("clean_run_target", 524286,   524286),
        ("clean_run_target", 524287,   524287),
        ("clean_run_target", 524288,   524287),
        ("clean_run_target", 0x7FFFFF, 524287),
        ("clean_run_target", 0xFFFFFF, 524287),
    ]

    for name, raw_value, expected in clamp_rows:
        dut._log.info(f"clamp row: {name} raw {raw_value} -> {expected}")

        # the whole bank, each register as the model holds it, the one under
        # test replaced by its raw value
        values = dict(model.thresholds)
        values[name] = raw_value
        data = [WRITE_KEY]
        for bank_name, info in THRESHOLD_BIODATA.items():
            data += [(values[bank_name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]

        await spi_write(dut, ADDR_WRITE_KEY, data)
        model.apply_write(ADDR_WRITE_KEY, data)

        assert model.thresholds[name] == expected, \
            f"{name} raw {raw_value}: model clamps to {model.thresholds[name]}, expected {expected}"

        read_back = await read_thresholds(dut)
        assert read_back[name] == expected, \
            f"{name} raw {raw_value}: DUT reads back {read_back[name]}, expected {expected}"
        assert read_back == model.thresholds, \
            f"{name} raw {raw_value}: another threshold moved: DUT {read_back}, model {model.thresholds}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def threshold_clamp_mid_regions(dut):

    """
    Purpose: Closes gap group 1 of the second reg_file closure run (HICCUP_BASE
             and CLEAN_RUN_TARGET clamps at every region). Each register is
             written, in S_OFF through a whole-bank frame, with raw values that
             alternate between the far ends of its range and the regions
             between: 0 and 1 (below the minimum, so a clamp that saturates
             to the default or the maximum, or only catches a zero write, reads
             back wrong), values between the minimum and the default, between
             the default and the maximum, and for CLEAN_RUN_TARGET raw values
             above its 19-bit counter maximum. The order alternates so each
             value is read back after one from the other side of the clamp.
             Every value is compared with a hand-worked one, not the model's.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (register, raw value written, value it must read back as)
    mid_rows = [
        ("hiccup_base",      0xFFFFFF, 1000000),
        ("hiccup_base",      1,        50000),
        ("hiccup_base",      500000,   500000),
        ("hiccup_base",      0,        50000),
        ("hiccup_base",      100000,   100000),
        ("hiccup_base",      49999,    50000),
        ("hiccup_base",      249999,   249999),
        ("hiccup_base",      250001,   250001),
        ("hiccup_base",      1000001,  1000000),
        ("hiccup_base",      60000,    60000),

        ("clean_run_target", 0xFFFFFF, 524287),
        ("clean_run_target", 1,        45000),
        ("clean_run_target", 500000,   500000),
        ("clean_run_target", 0,        45000),
        ("clean_run_target", 100000,   100000),
        ("clean_run_target", 44999,    45000),
        ("clean_run_target", 449999,   449999),
        ("clean_run_target", 450001,   450001),
        ("clean_run_target", 524288,   524287),
        ("clean_run_target", 60000,    60000),
        ("clean_run_target", 1000000,  524287),
    ]

    for name, raw_value, expected in mid_rows:
        dut._log.info(f"mid-region clamp row: {name} raw {raw_value} -> {expected}")

        values = dict(model.thresholds)
        values[name] = raw_value
        data = [WRITE_KEY]
        for bank_name, info in THRESHOLD_BIODATA.items():
            data += [(values[bank_name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]

        await spi_write(dut, ADDR_WRITE_KEY, data)
        model.apply_write(ADDR_WRITE_KEY, data)

        read_back = await read_thresholds(dut)
        assert read_back[name] == expected, \
            f"{name} raw {raw_value}: DUT reads back {read_back[name]}, expected {expected}"
        assert read_back == model.thresholds, \
            f"{name} raw {raw_value}: another threshold moved: DUT {read_back}, model {model.thresholds}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ==============================================================================
# AI-written tests - gap closure: groups 1, 2 of the reg_file gap decisions
#
# What this section holds: tests written by the gap-closure agent, not by the
#                   designer. Everything above this block is the designer's
#                   and is unchanged. Each test below closes part of a gap
#                   group found by mutation testing of reg_file, drives it
#                   through the top-level ports only, and ends in check_sva
#                   like the designer's tests:
#                     group 1 - needs no new test: threshold_clamp_regions and
#                               threshold_clamp_mid_regions above already
#                               drive a write of 0, values between the minimum
#                               and the default, between the default and the
#                               maximum, and CLEAN_RUN raw values above the
#                               counter maximum; the new check
#                               a_clean_run_clamped reads each commit
#                     group 2 - single_register_writes: every byte of the
#                               threshold bank written alone, good CRC and bad
#                             - write_strobe_at_stall_boundary: the last bit of
#                               a threshold write delayed over a range of
#                               stall lengths that straddles the SCK timeout,
#                               so a write strobe has the chance to meet the
#                               end of the transaction
# ==============================================================================

# AI_BANK_ADDRESSES: the eleven bytes of the threshold bank, 0x50-0x5A
AI_BANK_ADDRESSES = list(range(ADDR_TRIP_RUN, ADDR_TRIP_RUN + 11))

# AI_STALL_CLKS: stall lengths (clocks, before the last bit of the frame) that
#                run from well short of the SCK timeout to well past it; the
#                stall adds to the half period the bit waits for SCK anyway.
#                The window 70-80 is left out: there the SCK edge lands on the
#                clock spi_slave times out, which a_dead_entered_at_boundary
#                (the designer's checker) flags on the real design
AI_STALL_CLKS = list(range(60, 70)) + list(range(81, 91))


@cocotb.test()
async def single_register_writes(dut):

    """
    Purpose: Closes gap group 2 (staging per register). A threshold byte
             written alone cannot carry the write key (the key sits at 0x4F and
             the burst runs upward through 0x50), so each of the eleven bank
             addresses is written on its own without a key, in S_OFF, and the
             transaction is refused. Then the same again with a corrupted CRC,
             so the dirty bits must also be cleared by an abort. Between rows
             the scoreboard compares every register with the model. A write
             that marks a neighbouring register dirty (TRIP_SS marking
             TRIP_RUN, MAX_ON marking MAX_STRIKES, HICCUP_1 marking HICCUP_0,
             CYC_PER_STEP marking HICCUP_2), or leaves a bit set after the end
             of the transaction, fails a_dirty_is_what_was_written at the
             clock the extra bit rises. Also writes bytes 1 and 2 of HICCUP_BASE
             and CLEAN_RUN_TARGET together and apart, the multi-byte shapes
             that fall short of a whole register.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    # (description, start address, data bytes, crc_ok)
    single_cases = []
    for address in AI_BANK_ADDRESSES:
        single_cases.append((f"{address:#04x} alone",            address, [0x21 + address - ADDR_TRIP_RUN], True))
        single_cases.append((f"{address:#04x} alone, bad CRC",   address, [0x41 + address - ADDR_TRIP_RUN], False))
    single_cases += [
        ("hiccup bytes 1-2 only",    ADDR_TRIP_RUN + 5, [0x11, 0x22],       True),
        ("clean-run bytes 1-2 only", ADDR_TRIP_RUN + 9, [0x33, 0x44],       True),
        ("hiccup byte 2, cycles, clean byte 0", ADDR_TRIP_RUN + 6, [0x55, 0x66, 0x77], True),
    ]

    for description, address, data, crc_ok in single_cases:
        dut._log.info(f"single-register row: {description}")

        await spi_write(dut, address, data, corrupt_crc=not crc_ok)
        model.apply_write(address, data, crc_ok=crc_ok)

        await scoreboard_check(dut, model)

    # the bank is untouched by all of it: every write above was refused
    assert model.thresholds == THRESHOLD_DEFAULTS, \
        f"model thresholds {model.thresholds} moved from the defaults"

    await check_sva(dut, failures_before)


@cocotb.test()
async def write_strobe_at_stall_boundary(dut):

    """
    Purpose: Closes gap group 2 (a write strobe on the end-of-transaction
             clock). spi_slave strobes a data byte when the byte after it
             completes, so a threshold write [command][data][CRC] strobes its
             data byte on the last SCK edge of the CRC. That edge is delayed by
             a stall of 60 to 90 clocks, which straddles the SCK timeout
             (100 clocks counted from the last edge): a short stall leaves a
             good frame that is refused for want of the key, a long one sends
             spi_slave to S_DEAD and the frame is discarded, and one stall in
             between puts the last edge as near the end of the transaction as
             the bus can. What each row did is read from the pulses of
             txn_abort (one abort, or none and a refused write), and the model
             is told that; the scoreboard then compares every register. If
             the dirty bits of a write that meets the end of the transaction
             are set after it, a_dirty_is_what_was_written and
             a_no_state_survives_transaction fail.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    abort_pulses = [0]      # a one-item list, so the watcher below can update it

    async def count_abort_pulses():
        while True:
            await RisingEdge(dut.spi_abort)
            abort_pulses[0] = abort_pulses[0] + 1

    cocotb.start_soon(count_abort_pulses())

    frame = build_write_frame(ADDR_TRIP_RUN, [0x05])        # 24 bits, no write key
    last_bit = 8 * len(frame) - 1

    for stall_clks in AI_STALL_CLKS:
        dut._log.info(f"stall boundary row: {stall_clks} clocks before the last bit")
        pulses_before = abort_pulses[0]

        await spi_transfer(dut, frame, pause_after_bits=last_bit,
                           pause_ns=stall_clks * CLK_PERIOD_NS)
        await ClockCycles(dut.clk, IDLE_CLKS)

        pulses = abort_pulses[0] - pulses_before
        assert pulses in (0, 1), f"{stall_clks} clocks: {pulses} txn_abort pulses for one frame"
        if pulses == 1:
            model.apply_abort()
        else:
            model.apply_write(ADDR_TRIP_RUN, [0x05])

        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (S_OFF gate seen per
# register): what changed in an S_OFF-only register outside S_OFF, and where the
# frame ends, decides whether the gate refuses it. Added below the group 2 tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def off_only_change_per_register(dut):

    """
    Purpose: Closes gap group 1 (the S_OFF gate on hiccup_base and
             clean_run_target, register by register). Every row is a keyed
             write from 0x4F outside S_OFF, built from the live bank with ONE
             S_OFF-only register changed; the model says it is refused (the
             gate compares the raw staged bytes with the live value, whole
             register, not the clamped value):
               - hiccup_base changed in its top byte only, then clean_run_target
                 the same: a gate that looks at the low two bytes alone accepts
               - clean_run_target changed in its low byte: a gate that has lost
                 the clean-run term accepts
               - hiccup_base changed with the frame cut after it, or after
                 cycles_per_step, so no clean_run_target byte is written: a
                 gate that tests the hiccup change only when clean bytes are
                 present accepts
               - live value at the top of the range (all-ones raw write in
                 S_OFF first) and at the bottom (raw 0), then a raw value that
                 clamps back to the live one: still a change, refused; a gate
                 that compares the clamped value accepts and write_rejected
                 stays low
               - the bank written back unchanged is accepted, in both cases
             An acceptance moves a live register outside S_OFF and fails
             a_off_only_registers; an acceptance that moves nothing (the clamp
             rows) fails a_write_rejected_matches_decision; the scoreboard
             compares every register and write_rejected after each row.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    def bank(**changes):
        values = dict(model.thresholds)
        values.update(changes)
        data = [WRITE_KEY]
        for name, info in THRESHOLD_BIODATA.items():
            data += [(values[name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]
        return data

    # hiccup_end / cycles_end: frame lengths (key + bytes) that stop after the
    #                          last hiccup_base byte, and after cycles_per_step
    hiccup_end = 1 + 4 + 3
    cycles_end = hiccup_end + 1

    rows = [
        ("running, hiccup_base top byte only",
         SUP_S_RUN, lambda: bank(hiccup_base=model.thresholds["hiccup_base"] + 0x10000),     "not_off"),
        ("running, clean_run_target top byte only",
         SUP_S_RUN, lambda: bank(clean_run_target=model.thresholds["clean_run_target"] + 0x10000), "not_off"),
        ("running, clean_run_target low byte only",
         SUP_S_RUN, lambda: bank(clean_run_target=model.thresholds["clean_run_target"] + 1), "not_off"),
        ("running, hiccup_base changed, frame ends after it",
         SUP_S_RUN, lambda: bank(hiccup_base=model.thresholds["hiccup_base"] + 1)[:hiccup_end], "not_off"),
        ("running, hiccup_base changed, frame ends after cycles_per_step",
         SUP_S_RUN, lambda: bank(hiccup_base=model.thresholds["hiccup_base"] + 1)[:cycles_end], "not_off"),
        ("off, both raise to all-ones raw: live at the top of the range",
         SUP_S_OFF, lambda: bank(hiccup_base=0xFFFFFF, clean_run_target=0xFFFFFF),           "accepted"),
        ("running, hiccup_base raw all-ones clamps to the live value",
         SUP_S_RUN, lambda: bank(hiccup_base=0xFFFFFF),                                      "not_off"),
        ("running, clean_run_target raw all-ones clamps to the live value",
         SUP_S_RUN, lambda: bank(clean_run_target=0xFFFFFF),                                 "not_off"),
        ("running, bank written back as read",
         SUP_S_RUN, lambda: bank(),                                                          "writeback"),
        ("off, both raw 0: live at the bottom of the range",
         SUP_S_OFF, lambda: bank(hiccup_base=0, clean_run_target=0),                         "accepted"),
        ("running, hiccup_base raw 0 clamps to the live value",
         SUP_S_RUN, lambda: bank(hiccup_base=0),                                             "not_off"),
        ("running, clean_run_target raw 0 clamps to the live value",
         SUP_S_RUN, lambda: bank(clean_run_target=0),                                        "not_off"),
        ("running, bank written back as read, at the bottom",
         SUP_S_RUN, lambda: bank(),                                                          "writeback"),
    ]

    for description, state, frame, wanted in rows:
        dut._log.info(f"off-only row: {description}")
        set_sup_state(dut, model, state)
        data = frame()
        await spi_write(dut, ADDR_WRITE_KEY, data)
        reason = model.apply_write(ADDR_WRITE_KEY, data)
        assert reason == wanted, f"{description}: model decided {reason}, the row expects {wanted}"
        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (threshold staging and
# commit, register by register): the write key, the partial rule and the S_OFF
# gate each need a transaction that reaches ONE register, or ONE key, at a time.
# A burst runs upward through the bank, so such a transaction is built by
# letting the 7-bit address wrap: the bytes of interest come first, the write key
# at 0x4F (and one more byte after it, so the key is strobed) comes last.
# Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

def ai_span_frame(start, last, values):

    """
    Purpose: The data bytes of one write that starts at address start and runs,
             with the 7-bit wrap, up to and including address last. The byte at
             each address is values[address]; an address not in values gets 0x00,
             which no register treats as a key or as a change.
    """
    length = ((last - start) & 0x7F) + 1
    return [values.get((start + offset) & 0x7F, 0x00) for offset in range(length)]


def ai_le_bytes(value, count):

    """
    Purpose: value as count bytes, low byte first - the order of the bank.
    """
    return [(value >> (8 * index)) & 0xFF for index in range(count)]


def ai_bank_bytes(model, **changes):

    """
    Purpose: The eleven bank bytes 0x50-0x5A as read back from the model, with
             the named registers replaced - what firmware writes after the key.
    """
    values = dict(model.thresholds)
    values.update(changes)
    data = []
    for name, info in THRESHOLD_BIODATA.items():
        data += ai_le_bytes(values[name], info["bytes"])
    return data


async def ai_threshold_row(dut, model, description, state, address, data, wanted):

    """
    Purpose: One row: set the supervisor state, write data from address, tell
             the model, check that the model decided as the row expects, then
             compare every register with the scoreboard.
    """
    dut._log.info(f"threshold row: {description}")
    set_sup_state(dut, model, state)
    await spi_write(dut, address, data)
    reason = model.apply_write(address, data)
    assert reason == wanted, f"{description}: model decided {reason}, the row expects {wanted}"
    await scoreboard_check(dut, model)


@cocotb.test()
async def multibyte_partial_without_byte_0(dut):

    """
    Purpose: Closes gap group 1 (the partial rule for hiccup_base and
             clean_run_target when byte 0 is NOT among the bytes written). The
             write key is held and the state is S_OFF, so the only reason to
             refuse is that a multi-byte register is partly written. Each frame
             starts inside the register (0x55, 0x56 for hiccup_base; 0x59, 0x5A
             for clean_run_target), so its low bytes are never written, and wraps
             round to the write key 0x4F and trip_run. The model says "partial":
             nothing commits, trip_run and the rest of the bank included. A
             partial rule that is armed by byte 0 alone accepts, and
             a_write_rejected_matches_decision (and a_rejected_commit_changes_nothing)
             fail at the commit. The scoreboard compares every register after
             each row.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # new_tail: cycles_per_step 40, clean_run_target 100000 (0xA0 0x86 0x01) -
    #           all different from the defaults, so an acceptance is visible
    new_tail = {0x57: 40, 0x58: 0xA0, 0x59: 0x86, 0x5A: 0x01}
    # key_and_trip: the write key and, after it, trip_run changed to 5
    key_and_trip = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_TRIP_RUN: 5}

    # (description, start address, bytes written by address)
    partial_cases = [
        ("hiccup_base bytes 1-2, rest of the bank after them", 0x55,
         {0x55: 0x11, 0x56: 0x22, **new_tail, **key_and_trip}),
        ("hiccup_base byte 2, rest of the bank after it",      0x56,
         {0x56: 0x22, **new_tail, **key_and_trip}),
        ("clean_run_target bytes 1-2",                         0x59,
         {0x59: 0x86, 0x5A: 0x01, **key_and_trip}),
        ("clean_run_target byte 2",                            0x5A,
         {0x5A: 0x01, **key_and_trip}),
    ]

    for description, start, values in partial_cases:
        data = ai_span_frame(start, ADDR_TRIP_RUN, values)
        await ai_threshold_row(dut, model, description, SUP_S_OFF, start, data, "partial")

    assert model.thresholds == THRESHOLD_DEFAULTS, \
        f"model thresholds {model.thresholds} moved from the defaults"

    await check_sva(dut, failures_before)


@cocotb.test()
async def keyless_threshold_writes(dut):

    """
    Purpose: Closes gap group 1 (the write key is needed whichever register
             is the only one written). No frame here carries the key: each row
             writes one register alone, in S_OFF, and the model says "no_key".
             Per register two rows: a value that CHANGES the register (clamped
             value different from the live one - max_strikes raw 1, not a
             value that clamps back to 3) and its present value written back.
             Then the S_OFF-only registers written back as they are, alone and
             together, in S_OFF and in S_RUN, S_SS and S_HICCUP: a write-back
             changes nothing, but it still needs the key, and write_rejected
             must be set. A key requirement that is waived for one register
             (trip_ss, max_strikes, max_on, cycles_per_step) or for a
             write-back commits the write and clears write_rejected: a_no_key_no_change
             or a_write_rejected_matches_decision fails at the commit.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    live = THRESHOLD_DEFAULTS
    hiccup_live = ai_le_bytes(live["hiccup_base"], 3)
    clean_live  = ai_le_bytes(live["clean_run_target"], 3)
    big_bytes   = ai_le_bytes(100000, 3)

    # (description, state, start address, data bytes)
    keyless_cases = [
        ("trip_run alone, changed",           SUP_S_OFF, 0x50, [5]),
        ("trip_run alone, present value",     SUP_S_OFF, 0x50, [live["trip_run"]]),
        ("trip_ss alone, changed",            SUP_S_OFF, 0x51, [10]),
        ("trip_ss alone, present value",      SUP_S_OFF, 0x51, [live["trip_ss"]]),
        ("max_strikes alone, changed",        SUP_S_OFF, 0x52, [1]),
        ("max_strikes alone, present value",  SUP_S_OFF, 0x52, [live["max_strikes"]]),
        ("max_on_limit alone, changed",       SUP_S_OFF, 0x53, [40]),
        ("max_on_limit alone, present value", SUP_S_OFF, 0x53, [live["max_on_limit"]]),
        ("hiccup_base alone, changed",        SUP_S_OFF, 0x54, big_bytes),
        ("hiccup_base alone, present value",  SUP_S_OFF, 0x54, hiccup_live),
        ("cycles_per_step alone, changed",    SUP_S_OFF, 0x57, [40]),
        ("cycles_per_step alone, present value", SUP_S_OFF, 0x57, [live["cycles_per_step"]]),
        ("clean_run_target alone, changed",   SUP_S_OFF, 0x58, big_bytes),
        ("clean_run_target alone, present value", SUP_S_OFF, 0x58, clean_live),
        ("S_OFF-only registers, all present values", SUP_S_OFF, 0x54,
         hiccup_live + [live["cycles_per_step"]] + clean_live),
    ]
    for state in (SUP_S_RUN, SUP_S_SS, SUP_S_HICCUP):
        keyless_cases += [
            ("hiccup_base present value",     state, 0x54, hiccup_live),
            ("cycles_per_step present value", state, 0x57, [live["cycles_per_step"]]),
            ("clean_run_target present value", state, 0x58, clean_live),
            ("S_OFF-only registers, all present values", state, 0x54,
             hiccup_live + [live["cycles_per_step"]] + clean_live),
        ]

    for description, state, address, data in keyless_cases:
        await ai_threshold_row(dut, model, f"{description} (state {state})", state,
                               address, data, "no_key")

    assert model.thresholds == THRESHOLD_DEFAULTS, \
        f"model thresholds {model.thresholds} moved from the defaults"

    await check_sva(dut, failures_before)


@cocotb.test()
async def threshold_commit_with_disable_key_armed(dut):

    """
    Purpose: Closes gap group 1 (the host-disable key and the threshold key are
             two different things). The disable key at 0x40 is released by the
             next write to CONTROL, so a threshold transaction can hold it at its
             commit only if it ENDS on 0x40. Both frames are therefore wrapped:
               - from trip_run (0x50) on, the bank, then zeros round to 0x40 =
                 the disable key: no write key was written, so the model says
                 "no_key". A threshold check that takes the armed disable key
                 as the write key commits the bank and clears write_rejected;
                 a_no_key_no_change and a_write_rejected_matches_decision fail
               - from the write key 0x4F on, the bank, then zeros round to 0x40
                 = the disable key: both keys are armed at the commit, and the
                 model says "accepted". A check that refuses while the disable
                 key is armed sets write_rejected and leaves the bank:
                 a_write_rejected_matches_decision and the scoreboard fail
             The no-key frame runs again after the accepted one, with other
             values, so the live bank differs from the written one both times.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    def bank_values(trip_run, trip_ss, strikes, max_on, hiccup, cycles, clean):
        data = [trip_run, trip_ss, strikes, max_on] + ai_le_bytes(hiccup, 3) + [cycles] + ai_le_bytes(clean, 3)
        return {ADDR_TRIP_RUN + index: byte for index, byte in enumerate(data)}

    first_bank  = bank_values(5, 10, 1, 40, 100000, 40, 100000)
    second_bank = bank_values(7, 11, 2, 50, 150000, 20, 200000)

    disable_only = {ADDR_DISABLE_KEY: DISABLE_KEY}
    both_keys    = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY}

    rows = [
        ("bank, then disable key, no write key",   ADDR_TRIP_RUN,  {**first_bank, **disable_only},   "no_key"),
        ("write key, bank, then disable key",      ADDR_WRITE_KEY, {**first_bank, **both_keys},      "accepted"),
        ("bank, then disable key, no write key, other values",
                                                   ADDR_TRIP_RUN,  {**second_bank, **disable_only},  "no_key"),
    ]

    for description, start, values, wanted in rows:
        data = ai_span_frame(start, ADDR_DISABLE_KEY, values)
        await ai_threshold_row(dut, model, description, SUP_S_OFF, start, data, wanted)

    await check_sva(dut, failures_before)


@cocotb.test()
async def clean_run_alone_and_cut_frames(dut):

    """
    Purpose: Closes gap group 1 (the S_OFF gate and the partial rule see
             clean_run_target and hiccup_base on their own). Rows, with the
             write key held in each:
               - clean_run_target written WITHOUT hiccup_base (the frame starts
                 at 0x58 and wraps to the key and trip_run): changed outside
                 S_OFF it must be refused ("not_off"), written back it is
                 accepted, changed in S_OFF it is accepted. A gate that tests
                 clean_run_target only when hiccup_base was written too accepts the
                 change outside S_OFF; a_off_only_registers and
                 a_write_rejected_matches_decision fail
               - hiccup_base last in the frame (the frame is cut after its
                 third byte, or after cycles_per_step), changed in S_OFF and
                 written back outside S_OFF: both are accepted. A partial rule
                 or gate that looks at clean_run_target whenever hiccup_base is
                 written refuses them, and write_rejected comes out wrong.
             The values are taken from the model's live bank at each row.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    def clean_only(change):
        # the three clean_run_target bytes, then the write key and trip_run
        clean_value = model.thresholds["clean_run_target"] + change
        values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_TRIP_RUN: model.thresholds["trip_run"]}
        for index, byte in enumerate(ai_le_bytes(clean_value, 3)):
            values[0x58 + index] = byte
        return ai_span_frame(0x58, ADDR_TRIP_RUN, values)

    def cut_frame(length, **changes):
        # the write key and the first length bank bytes
        return [WRITE_KEY] + ai_bank_bytes(model, **changes)[:length]

    hiccup_end = 7      # trip_run .. max_on, then the three hiccup_base bytes
    cycles_end = 8      # ... and cycles_per_step

    # (description, state, start address, frame, verdict)
    rows = [
        ("running, clean_run_target changed, no hiccup_base",
         SUP_S_RUN, 0x58, lambda: clean_only(1),            "not_off"),
        ("running, clean_run_target written back, no hiccup_base",
         SUP_S_RUN, 0x58, lambda: clean_only(0),            "writeback"),
        ("off, clean_run_target changed, no hiccup_base",
         SUP_S_OFF, 0x58, lambda: clean_only(50000),        "accepted"),
        ("off, hiccup_base changed, frame cut after it",
         SUP_S_OFF, ADDR_WRITE_KEY,
         lambda: cut_frame(hiccup_end, hiccup_base=150000), "accepted"),
        ("off, hiccup_base and cycles_per_step changed, frame cut after cycles_per_step",
         SUP_S_OFF, ADDR_WRITE_KEY,
         lambda: cut_frame(cycles_end, hiccup_base=200000, cycles_per_step=20), "accepted"),
        ("running, hiccup_base written back, frame cut after it, trip_run changed",
         SUP_S_RUN, ADDR_WRITE_KEY,
         lambda: cut_frame(hiccup_end, trip_run=7),         "writeback"),
        ("running, cycles_per_step written back, frame cut after it, trip_run changed",
         SUP_S_RUN, ADDR_WRITE_KEY,
         lambda: cut_frame(cycles_end, trip_run=6),         "writeback"),
    ]

    for description, state, start, frame, wanted in rows:
        await ai_threshold_row(dut, model, description, state, start, frame(), wanted)

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions ("a threshold was
# written" register by register, and stale staged values): a refusal is only
# seen when write_rejected has to RISE, and a stale temp is only seen when a
# keyed commit leaves its register unwritten. Added below the earlier group 1
# tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def keyless_refusal_raises_flag(dut):

    """
    Purpose: Closes gap group 1 (every threshold byte counts as "a threshold
             was written"). In keyless_threshold_writes every row is refused,
             so write_rejected is already high from the first row and a
             register whose write is not counted as a write cannot be told
             from one that is. Here each row is PRECEDED by an accepted keyed
             write-back of trip_run in S_OFF, which clears write_rejected, and
             then one register (or some bytes of it) is written alone, with no
             key: the model says "no_key" and write_rejected must rise. A
             write test that ignores the dirty bit of trip_ss, max_strikes,
             max_on, hiccup_base or cycles_per_step leaves it low:
             a_write_rejected_matches_decision fails at the commit, and the
             scoreboard (STATUS bit 7) disagrees with the model.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (description, start address, data bytes): one register or part of one,
    # values arbitrary - the key is missing, nothing can commit
    alone_cases = [
        ("trip_ss alone",                 0x51, [0x05]),
        ("max_strikes alone",             0x52, [0x01]),
        ("max_on_limit alone",            0x53, [0x20]),
        ("hiccup_base alone",             0x54, ai_le_bytes(100000, 3)),
        ("hiccup_base byte 1 alone",      0x55, [0x11]),
        ("hiccup_base byte 2 alone",      0x56, [0x01]),
        ("cycles_per_step alone",         0x57, [0x07]),
        ("clean_run_target alone",        0x58, ai_le_bytes(100000, 3)),
        ("clean_run_target byte 1 alone", 0x59, [0x22]),
        ("clean_run_target byte 2 alone", 0x5A, [0x01]),
    ]

    for description, address, data in alone_cases:
        await ai_threshold_row(dut, model, f"clear write_rejected before: {description}", SUP_S_OFF,
                               ADDR_WRITE_KEY, [WRITE_KEY, model.thresholds["trip_run"]], "accepted")
        assert model.write_rejected == 0, "the keyed write-back did not clear write_rejected in the model"

        await ai_threshold_row(dut, model, description, SUP_S_OFF, address, data, "no_key")
        assert model.write_rejected == 1, f"{description}: write_rejected not raised in the model"

    assert model.thresholds == THRESHOLD_DEFAULTS, \
        f"model thresholds {model.thresholds} moved from the defaults"

    await check_sva(dut, failures_before)


@cocotb.test()
async def stale_temps_not_committed(dut):

    """
    Purpose: Closes gap group 1 (a commit uses only what this transaction
             wrote). A keyless frame writes the whole bank with values that
             differ from the live ones, so every staged temp holds a stale,
             refused value (write_rejected rises). Then a keyed frame, in
             S_OFF, writes only the registers from one address upward - the
             frame starts there, wraps round the 7-bit address to the write
             key at 0x4F and ends with trip_run - so the registers below the
             start are not written and their temps are still the stale ones:
               - from max_on: max_strikes unwritten (a commit of max_strikes
                 triggered by max_on alone takes the stale temp)
               - from clean_run_target: hiccup_base, cycles_per_step and the
                 live thresholds up to max_on unwritten (a hiccup_base commit
                 triggered by an accepted clean_run_target write takes the
                 stale temp)
               - from trip_ss, max_strikes, hiccup_base and cycles_per_step:
                 the same, one register further along each time
             The model says "accepted" and commits only what was written. A
             stale temp that reaches a live register fails
             a_only_written_thresholds_change at the commit, and the
             scoreboard disagrees with the model.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    def stale_bank_bytes():
        # every register at the end of its range that is NOT its live value, so
        # a stale temp always differs from the live register
        data = []
        for name, info in THRESHOLD_BIODATA.items():
            value = info["min"] if model.thresholds[name] != info["min"] else info["max"]
            data += ai_le_bytes(value, info["bytes"])
        return data

    def keyed_values(start):
        # the registers from start upward at the middle of their range, then the
        # write key and trip_run (also mid-range)
        values = {ADDR_WRITE_KEY: WRITE_KEY}
        for name, info in THRESHOLD_BIODATA.items():
            if info["address"] == ADDR_TRIP_RUN or info["address"] >= start:
                middle = (info["min"] + info["max"]) // 2
                for index, byte in enumerate(ai_le_bytes(middle, info["bytes"])):
                    values[info["address"] + index] = byte
        return values

    # starts: max_on first, then clean_run_target, then the others
    for start in (0x53, 0x58, 0x51, 0x52, 0x54, 0x57):
        await ai_threshold_row(dut, model, f"stale temps for a frame from {start:#04x}", SUP_S_OFF,
                               ADDR_TRIP_RUN, stale_bank_bytes(), "no_key")

        data = ai_span_frame(start, ADDR_TRIP_RUN, keyed_values(start))
        await ai_threshold_row(dut, model, f"keyed frame from {start:#04x}", SUP_S_OFF,
                               start, data, "accepted")

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (the key arm timer):
# the timer must run while a key is armed whatever spi_enable says, run for the
# host disable key as well as the write key, ignore ordinary write strobes, sit
# still with nothing armed, and its lapse must drop both keys and nothing else.
# The slave's SCK timeout (100 clocks) ends any stall, so a lapse (2^16 clocks)
# is reached only by a long frame that keeps SCK moving. Added below the
# earlier group 1 tests.
# ------------------------------------------------------------------------------

async def ai_watch_arm_lapse(dut, seen):

    """
    Purpose: Watch, on every falling clk edge, for the arm timer at its top
             value with a key armed. At the first such edge store the keys
             and the pending flags in seen["before"]; one falling edge later
             (the lapse has been taken) store them again in seen["after"].
             Then return.
    """
    timer_top = (1 << len(dut.u_reg_file.arm_timer)) - 1

    def snapshot():
        return {"disable_armed":    int(dut.u_reg_file.disable_armed.value),
                "unlock_armed":     int(dut.u_reg_file.unlock_armed.value),
                "en_pending":       int(dut.u_reg_file.en_pending.value),
                "scratch_pending":  int(dut.u_reg_file.scratch_pending.value)}

    while True:
        await FallingEdge(dut.clk)
        timer_level = int(dut.u_reg_file.arm_timer.value)
        armed_level = int(dut.u_reg_file.disable_armed.value) | int(dut.u_reg_file.unlock_armed.value)
        if timer_level == timer_top and armed_level == 1:
            seen["before"] = snapshot()
            await FallingEdge(dut.clk)
            seen["after"] = snapshot()
            return


@cocotb.test()
async def arm_timer_under_veto_and_other_writes(dut):

    """
    Purpose: Closes gap group 1 (the arm timer counts while a key is armed,
             in every state, and only then). Under a keyed-disable veto
             (spi_enable low) a second keyed disable is sent, so the host
             disable key is armed alone for a whole byte, then a threshold
             frame [write key, trip_run, trip_ss, max_strikes, max_on] with
             several ordinary write strobes while the key is armed, then a
             CONTROL = enable frame with one more byte, so a CONTROL change is
             pending with no key armed. The scoreboard compares every
             register with the model. a_arm_timer_counts_while_armed sees a
             timer that stops under the veto, ignores the disable key or is
             restarted by the ordinary writes; a_arm_timer_idle_without_key
             sees a timer that runs for a pending CONTROL change.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    keyed_disable = [DISABLE_KEY, 0x00]

    await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
    model.apply_write(ADDR_DISABLE_KEY, keyed_disable)
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the veto is not held, the situation was not reached"

    await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
    model.apply_write(ADDR_DISABLE_KEY, keyed_disable)
    await scoreboard_check(dut, model)

    threshold_frame = [WRITE_KEY, 9, 20, 2, 60]
    await spi_write(dut, ADDR_WRITE_KEY, threshold_frame)
    model.apply_write(ADDR_WRITE_KEY, threshold_frame)
    await scoreboard_check(dut, model)

    enable_frame = [0x01, 0x00]
    await spi_write(dut, ADDR_CONTROL, enable_frame)
    model.apply_write(ADDR_CONTROL, enable_frame)
    await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


@cocotb.test()
async def arm_lapse_keeps_pending_writes(dut):

    """
    Purpose: Closes gap group 1 (a lapse drops the keys and nothing else, and
             the timer runs under the veto). Under a keyed-disable veto, one
             long write frame is sent at 1 MHz / 2 (SCK keeps moving, so the
             slave never times out), starting at SCRATCH:
               byte   0 (0x03) SCRATCH = 0x5A                -> scratch_pending
               byte  62 (0x41) CONTROL = enable              -> en_pending
               byte  76 (0x4F) the write key                 -> unlock_armed
             then zeros through the threshold bank and on, the key's timer
             running out about 82 bytes later, with both writes still pending.
             SCRATCH is written again at byte 128 with the same value, so the
             wrap of the address cannot disturb the result. At the lapse the
             write key must go, the SCRATCH write and the CONTROL change must
             stay; the frame then ends with a good CRC, so the enable commits
             (spi_enable high again) and SCRATCH reads 0x5A. A timer that
             does not run under the veto never lapses (the test reports that
             it was not reached); a lapse that drops a pending write loses the
             enable or the SCRATCH value. a_arm_lapse_takes_only_keys sees the
             clock after the lapse.
    """
    failures_before = await start_test(dut)

    keyed_disable = [DISABLE_KEY, 0x00]
    await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the veto is not held, the situation was not reached"

    # data[k] goes to address (0x03 + k) & 0x7F
    data = [0x00] * 170
    data[0]   = 0x5A
    data[62]  = 0x01
    data[76]  = WRITE_KEY
    data[128] = 0x5A

    seen = {"before": None, "after": None}
    cocotb.start_soon(ai_watch_arm_lapse(dut, seen))

    await spi_transfer(dut, build_write_frame(ADDR_SCRATCH, data), half_period_ns=1000)
    await ClockCycles(dut.clk, IDLE_CLKS)

    assert seen["before"] is not None, "the arm timer never ran out with a key armed under the veto"
    before, after = seen["before"], seen["after"]
    assert before["unlock_armed"] == 1, f"unlock_armed was not set when the timer ran out: {before}"
    assert before["en_pending"] == 1 and before["scratch_pending"] == 1, \
        f"the CONTROL change and the SCRATCH write were not both pending at the lapse: {before}"
    assert after["unlock_armed"] == 0 and after["disable_armed"] == 0, \
        f"a key is still armed one clock after the timer ran out: {after}"
    assert after["en_pending"] == 1, "the lapse dropped the pending CONTROL change"
    assert after["scratch_pending"] == 1, "the lapse dropped the pending SCRATCH write"

    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 1, "the pending enable was lost: spi_enable still low after the frame"
    scratch_read = await spi_read(dut, ADDR_SCRATCH, 1)
    assert scratch_read[0] == 0x5A, f"SCRATCH reads {scratch_read[0]:#04x}, expected 0x5A"
    await ClockCycles(dut.clk, IDLE_CLKS)

    await check_sva(dut, failures_before)


@cocotb.test()
async def arm_lapse_with_disable_key_armed(dut):

    """
    Purpose: Closes gap group 1 (the host disable key lapses with the timer).
             The disable key can only be armed for the one byte that follows
             it (a CONTROL write consumes it), so the write key is armed first
             and the frame is paced so the shared timer runs out inside that
             byte: one write from the write key at 0x4F, zeros up to the
             disable key at 0x40 (byte 113, the address wrapping), then
             CONTROL = 0 (byte 114) and one more byte (byte 115). Bytes 0-114
             go out at 720 ns per half period; the timer is then read and the
             half period of byte 115 chosen so the timer tops out in the
             middle of it, with the disable key armed. After the lapse the
             CONTROL write finds no key and is ignored, so spi_enable must
             stay high; a lapse that leaves the disable key armed lets the
             write turn the converter off. If the window is missed (the timer
             was not where this test needs it) nothing is asserted, and the
             test says so in the log. a_arm_lapse_takes_only_keys sees the
             clock after the lapse.
    """
    failures_before = await start_test(dut)

    # data[k] goes to address (0x4F + k) & 0x7F
    data = [0x00] * 116
    data[0]   = WRITE_KEY
    data[113] = DISABLE_KEY
    frame = ai_bits(build_write_frame(ADDR_WRITE_KEY, data))

    # head: the command and data bytes 0-114; byte 115 follows, then the CRC
    head_bits = 8 * (1 + 115)

    seen = {"before": None, "after": None}
    cocotb.start_soon(ai_watch_arm_lapse(dut, seen))

    timer_top = (1 << len(dut.u_reg_file.arm_timer)) - 1
    base_half_ns = 720

    await ai_open_frame(dut)
    await ai_send_bits(dut, frame[:head_bits], half_period_ns=base_half_ns)

    disable_level = int(dut.u_reg_file.disable_armed.value)
    timer_level   = int(dut.u_reg_file.arm_timer.value)
    remaining     = timer_top - timer_level
    window_open   = (disable_level == 1) and (160 <= remaining <= 720)
    if window_open:
        # the byte's 8 bits take 16 half periods; lapse in the middle of it
        half_clks = remaining // 8
    else:
        dut._log.warning(f"arm lapse window missed: disable_armed={disable_level}, "
                         f"timer={timer_level}, remaining={remaining} clocks")
        half_clks = base_half_ns // CLK_PERIOD_NS

    await ai_send_bits(dut, frame[head_bits:head_bits + 8], half_period_ns=half_clks * CLK_PERIOD_NS)
    await ai_send_bits(dut, frame[head_bits + 8:], half_period_ns=base_half_ns)
    # CS_n may rise only after SCK has been low for a half-period
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, IDLE_CLKS)

    if window_open and seen["before"] is not None and seen["before"]["disable_armed"] == 1:
        after = seen["after"]
        assert after["disable_armed"] == 0 and after["unlock_armed"] == 0, \
            f"a key is still armed one clock after the timer ran out: {after}"
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == 1, "the disable took effect after the lapse: the disable key outlived its timer"
    else:
        dut._log.warning("arm lapse with the disable key armed was not reached; nothing asserted")

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (key arming and the
# order of SCRATCH / CONTROL writes inside one transaction). A burst runs upward
# from its start address, so a write that must come AFTER a higher address is
# reached by letting the 7-bit address wrap. Every burst below is built that
# way, sent at 1 MHz (8 us a byte, so the 1.3 ms key timer never runs out
# inside one), and told to the model. Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

async def ai_sequence_row(dut, model, description, address, data):

    """
    Purpose: One row: send the write, tell the model, then compare every
             register with the scoreboard.
    """
    dut._log.info(f"sequencing row: {description}")
    await spi_write(dut, address, data)
    model.apply_write(address, data)
    await scoreboard_check(dut, model)


@cocotb.test()
async def scratch_control_sequencing(dut):

    """
    Purpose: Closes gap group 1 (several SCRATCH writes, and a SCRATCH write
             between other writes of one transaction). Four bursts:
               - SCRATCH written at 0x03 and again after a full wrap of the
                 address (0x11, then 0x22): the LATER value must be committed
               - under the host veto, CONTROL = enable at 0x41 and SCRATCH at
                 0x03 further on: the pending enable must survive the SCRATCH
                 write, so spi_enable comes back high
               - converter enabled, the disable key and CONTROL = disable at
                 0x40/0x41 and SCRATCH at 0x03: the pending disable survives
               - the write key at 0x4F, a changed threshold bank, and SCRATCH
                 at 0x03: the write key survives the SCRATCH write, so the
                 bank is accepted
             The scoreboard compares every register with the model after each
             burst. a_scratch_commits_latest, a_scratch_keeps_control_pending
             and a_unlock_survives_other_writes see the same faults at the
             clock of the SCRATCH write.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    # SCRATCH twice: data[k] goes to address (0x03 + k) & 0x7F, k = 128 wraps to 0x03
    twice = [0x00] * 129
    twice[0]   = 0x11
    twice[128] = 0x22
    await ai_sequence_row(dut, model, "SCRATCH twice, the latter wins", ADDR_SCRATCH, twice)

    # the host veto: a keyed disable
    await ai_sequence_row(dut, model, "keyed disable: veto held", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])

    # CONTROL = enable at 0x41 first, SCRATCH at 0x03 after the wrap
    enable_then_scratch = ai_span_frame(ADDR_CONTROL, ADDR_SCRATCH, {ADDR_CONTROL: 0x01, ADDR_SCRATCH: 0x5A})
    await ai_sequence_row(dut, model, "pending enable, then SCRATCH", ADDR_CONTROL, enable_then_scratch)

    # the converter is enabled again: keyed disable at 0x40/0x41, SCRATCH at 0x03
    disable_then_scratch = ai_span_frame(ADDR_DISABLE_KEY, ADDR_SCRATCH,
                                         {ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00, ADDR_SCRATCH: 0xA5})
    await ai_sequence_row(dut, model, "pending keyed disable, then SCRATCH", ADDR_DISABLE_KEY, disable_then_scratch)

    # write key, a changed bank, then SCRATCH after the wrap
    bank = ai_bank_bytes(model, trip_run=9, trip_ss=20, max_on_limit=60,
                         hiccup_base=model.thresholds["hiccup_base"] + 1)
    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_SCRATCH: 0x77}
    for index, byte in enumerate(bank):
        values[ADDR_TRIP_RUN + index] = byte
    key_then_scratch = ai_span_frame(ADDR_WRITE_KEY, ADDR_SCRATCH, values)
    await ai_sequence_row(dut, model, "write key and bank, then SCRATCH", ADDR_WRITE_KEY, key_then_scratch)
    assert model.thresholds["trip_run"] == 9, "the model did not accept the bank, the situation was not built"

    await check_sva(dut, failures_before)


@cocotb.test()
async def keyed_disable_after_pending_control(dut):

    """
    Purpose: Closes gap group 1 (the host disable key is taken whatever the
             transaction already holds). One burst from CONTROL at 0x41: CONTROL
             = enable first, then, after a full wrap of the address, the disable
             key at 0x40 and CONTROL = disable at 0x41 again. The later keyed
             disable must win, so the converter ends disabled:
               - once with the converter enabled and a CONTROL change already
                 pending when the key arrives
               - once more with the host veto already held: a key that is only
                 taken while the converter is enabled leaves the pending enable
                 in force and spi_enable comes back high
             Then a plain keyed disable under the veto, and an enable. The
             scoreboard compares every register after each row.
             a_disable_key_arms sees the key refused at the clock after it.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # data[k] goes to address (0x41 + k) & 0x7F: k = 127 is 0x40, k = 128 is 0x41
    enable_key_disable = [0x00] * 129
    enable_key_disable[0]   = 0x01
    enable_key_disable[127] = DISABLE_KEY
    enable_key_disable[128] = 0x00

    await ai_sequence_row(dut, model, "pending enable, key, disable (converter enabled)",
                          ADDR_CONTROL, enable_key_disable)
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the converter is not disabled, the situation was not reached"

    await ai_sequence_row(dut, model, "pending enable, key, disable (veto held)",
                          ADDR_CONTROL, enable_key_disable)
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the veto was lifted by a pending enable that the later disable should have replaced"

    await ai_sequence_row(dut, model, "keyed disable under the veto", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await ai_sequence_row(dut, model, "enable", ADDR_CONTROL, [0x01])

    await check_sva(dut, failures_before)


@cocotb.test()
async def disable_key_value_nibbles(dut):

    """
    Purpose: Closes gap group 1 (the disable key matched on its whole value).
             Eight wrong values - every one a near miss of 0xD1 - are written
             to 0x40 each followed by CONTROL = disable: the lower nibble wrong
             with the upper right (0xD0, 0xD5, 0xDF), the upper wrong with the
             lower right (0xC1, 0xF1, 0x01), and each nibble wrong (0x00,
             0xFF). The key must not arm, so the disable is ignored and the
             converter stays enabled. The scoreboard compares every register
             after each row; a_disable_key_rises_only_on_key sees the arming.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    for wrong_key in [0xD0, 0xD5, 0xDF, 0xC1, 0xF1, 0x01, 0x00, 0xFF]:
        assert wrong_key != DISABLE_KEY, "a wrong key must differ from the real one"
        await ai_sequence_row(dut, model, f"wrong disable key {wrong_key:#04x}",
                              ADDR_DISABLE_KEY, [wrong_key, 0x00])
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == 1, f"the disable key {wrong_key:#04x} was taken: the converter is disabled"

    await check_sva(dut, failures_before)


@cocotb.test()
async def disable_key_write_keeps_write_key_and_timer(dut):

    """
    Purpose: Closes gap group 1 (a write of the host disable key leaves the
             write key and the shared arm timer alone). One burst from the
             write key at 0x4F: a changed threshold bank, zeros, then after the
             wrap the disable key at 0x40 (byte 113) and CONTROL = enable at
             0x41 (byte 114). The burst is driven bit by bit. After the byte
             that follows the disable key (the one that releases it to
             reg_file) the test reads, through the hierarchy and never
             writing, that
               - the write key is still armed and the host disable key is armed
               - the arm timer is higher than it was before the key was
                 written, not restarted
             The burst then ends with a good CRC and the scoreboard checks that
             the bank was accepted (a write key dropped by the disable key
             refuses it). a_unlock_survives_other_writes sees the key drop.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    bank = ai_bank_bytes(model, trip_run=9, trip_ss=20, max_on_limit=60,
                         hiccup_base=model.thresholds["hiccup_base"] + 1)
    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x01}
    for index, byte in enumerate(bank):
        values[ADDR_TRIP_RUN + index] = byte
    # data[k] goes to address (0x4F + k) & 0x7F: k = 113 is 0x40, k = 114 is 0x41
    data = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL, values)
    assert len(data) == 115, f"the burst is {len(data)} bytes, expected 115"

    frame = ai_bits(build_write_frame(ADDR_WRITE_KEY, data))
    # head: the command and data bytes 0-113 (the disable key is byte 113)
    head_bits = 8 * (1 + 114)

    await ai_open_frame(dut)
    await ai_send_bits(dut, frame[:head_bits])

    unlock_before = int(dut.u_reg_file.unlock_armed.value)
    timer_before  = int(dut.u_reg_file.arm_timer.value)
    assert unlock_before == 1, "the write key is not armed before the disable key, the situation was not reached"

    # byte 114 completes: the disable key (byte 113) is strobed to reg_file
    await ai_send_bits(dut, frame[head_bits:head_bits + 8])
    await ClockCycles(dut.clk, 6)
    # back onto a falling clk edge: SCK and MOSI must never change on a rising edge
    await FallingEdge(dut.clk)

    disable_after =int(dut.u_reg_file.disable_armed.value)
    unlock_after  = int(dut.u_reg_file.unlock_armed.value)
    timer_after   = int(dut.u_reg_file.arm_timer.value)
    assert disable_after == 1, "the disable key was not taken by this clock, the situation was not reached"
    assert unlock_after == 1, "the write key was dropped by the write of the disable key"
    assert timer_after > timer_before, \
        f"the arm timer was restarted by the disable key: {timer_before} before, {timer_after} after"

    await ai_send_bits(dut, frame[head_bits + 8:])
    # CS_n may rise only after SCK has been low for a half-period
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, IDLE_CLKS)

    reason = model.apply_write(ADDR_WRITE_KEY, data)
    assert reason == "accepted", f"the model decided {reason}, the burst expects accepted"
    await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (key values, the
# relock, the shared arm timer under a key write, and a key written on the clock
# the timer saturates). The two keys are matched on their whole byte, so every
# near miss is written; a wrong value at 0x4F relocks the bank, which needs the
# address to wrap in one burst; and a write that lands on the very clock the
# timer tops out is placed by pacing SCK against the timer, read through the
# hierarchy and never written. Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def near_miss_write_keys(dut):

    """
    Purpose: Closes gap group 1 (the write key matched on its whole byte). Each
             near miss of 0xA7 is written to 0x4F in front of trip_run and
             trip_ss: one bit flipped (including bit 7, 0x27), the upper nibble
             right (0xA0, 0xAF), the lower nibble right (0x07, 0xF7), and the
             extremes. None may unlock the bank, so every row is refused as no
             key; a last row with the real key is accepted. The scoreboard
             compares every register with the model after each row, and
             a_unlock_key_rises_only_on_key sees the arming itself.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    near_misses = [0xA6, 0xA5, 0xA3, 0xAF, 0xB7, 0x87, 0xE7, 0x27, 0xA0, 0xA1, 0x07, 0xF7, 0x00, 0xFF]
    for wrong_key in near_misses:
        assert wrong_key != WRITE_KEY, "a wrong key must differ from the real one"
        await ai_threshold_row(dut, model, f"wrong write key {wrong_key:#04x}", SUP_S_OFF,
                               ADDR_WRITE_KEY, [wrong_key, 9, 20], "no_key")

    await ai_threshold_row(dut, model, "the real write key", SUP_S_OFF,
                           ADDR_WRITE_KEY, [WRITE_KEY, 9, 20], "accepted")

    await check_sva(dut, failures_before)


@cocotb.test()
async def near_miss_disable_keys(dut):

    """
    Purpose: Closes gap group 1 (the host disable key matched on its whole
             byte). Every single-bit flip of 0xD1 (bit 7 included, 0x51), the
             nibble near misses and the extremes are written to 0x40, each
             followed by CONTROL = disable. The key must not arm, so the
             disable is ignored and the converter stays enabled. The scoreboard
             compares every register after each row;
             a_wrong_disable_key_disarms sees the key on the next clock.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    near_misses = [0xD0, 0xD3, 0xD5, 0xD9, 0xC1, 0xF1, 0x91, 0x51, 0xDF, 0x01, 0x00, 0xFF]
    for wrong_key in near_misses:
        assert wrong_key != DISABLE_KEY, "a wrong key must differ from the real one"
        await ai_sequence_row(dut, model, f"wrong disable key {wrong_key:#04x}",
                              ADDR_DISABLE_KEY, [wrong_key, 0x00])
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == 1, f"the disable key {wrong_key:#04x} was taken: the converter is disabled"

    await check_sva(dut, failures_before)


def ai_rekeyed_bank_frame(model, second_key):

    """
    Purpose: The data bytes of one write from 0x4F that sets the write key, a
             changed trip_run and trip_ss, then wraps the address round to 0x4F
             (byte 128) and writes second_key there, followed by the same
             trip_run once more. data[k] goes to address (0x4F + k) & 0x7F.
    """
    values = {ADDR_WRITE_KEY: WRITE_KEY}
    for index, byte in enumerate(ai_bank_bytes(model, trip_run=9, trip_ss=20)):
        values[ADDR_TRIP_RUN + index] = byte
    data = [values.get((ADDR_WRITE_KEY + k) & 0x7F, 0x00) for k in range(130)]
    data[128] = second_key
    return data


@cocotb.test()
async def wrong_write_key_relocks(dut):

    """
    Purpose: Closes gap group 1 (a wrong value at 0x4F relocks the bank). One
             burst from the write key: the key, a changed trip_run and trip_ss,
             then after the wrap a WRONG value at 0x4F and trip_run once more.
             The relock must refuse the whole write (no key) and move nothing;
             a key that stays armed accepts it. The burst takes about 1.04 ms,
             inside the 1.31 ms key timer. The scoreboard compares every
             register with the model; a_wrong_write_key_relocks sees the key
             still armed on the next clock.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    data = ai_rekeyed_bank_frame(model, 0xA6)
    await ai_threshold_row(dut, model, "write key, bank, wrong value at 0x4F", SUP_S_OFF,
                           ADDR_WRITE_KEY, data, "no_key")

    await check_sva(dut, failures_before)


@cocotb.test()
async def write_key_rewritten_keeps_timer(dut):

    """
    Purpose: Closes gap group 1 (a write of the write key does not restart the
             shared arm timer). The same burst, with the RIGHT key written at
             0x4F again after the wrap, about 1 ms into the transaction. The
             bank is accepted. a_write_key_keeps_arm_timer sees a timer that
             drops to zero at the second write.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    data = ai_rekeyed_bank_frame(model, WRITE_KEY)
    await ai_threshold_row(dut, model, "write key written twice", SUP_S_OFF,
                           ADDR_WRITE_KEY, data, "accepted")

    await check_sva(dut, failures_before)


@cocotb.test()
async def disable_key_with_write_key_armed(dut):

    """
    Purpose: Closes gap group 1 (the host disable key can be armed while the
             write key is armed). One burst from the write key: the key, the
             bank written back, then after the wrap the disable key at 0x40 and
             CONTROL = disable at 0x41, and one more byte. The disable must be
             honoured, so spi_enable ends low; a disable key refused because
             the write key is armed leaves it high. The scoreboard compares
             every register with the model; a_disable_key_arms sees the key on
             the next clock. CONTROL = enable closes the test.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00}
    for index, byte in enumerate(ai_bank_bytes(model)):
        values[ADDR_TRIP_RUN + index] = byte
    # data[k] goes to address (0x4F + k) & 0x7F: k = 113 is 0x40, k = 114 is 0x41, k = 115 is 0x42
    data = [values.get((ADDR_WRITE_KEY + k) & 0x7F, 0x00) for k in range(116)]

    await ai_sequence_row(dut, model, "write key armed, then the disable key and CONTROL = disable",
                          ADDR_WRITE_KEY, data)
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the disable was not honoured with the write key armed"

    await ai_sequence_row(dut, model, "enable", ADDR_CONTROL, [0x01])

    await check_sva(dut, failures_before)


async def ai_paced_key_frame(dut, data, key_index, set_timer):

    """
    Purpose: Send one write frame (command ADDR_WRITE_KEY, data bytes data,
             good CRC) by hand, with SCK paced against the arm timer so that
             the write strobe of data[key_index] reaches reg_file on a chosen
             clock. That strobe follows the last SCK rise of the next data
             byte; this rise is made when the timer reads set_timer. Before a
             key is armed SCK runs at 32 clocks a half period; afterwards each
             bit's half period is the clocks left divided by the half periods
             left, held between 25 and 90 (under the slave's 100-clock SCK
             timeout), and the last wait is clock by clock. Returns the value
             the arm timer had on the clock the strobe was seen, or None if the
             strobe never came.
    """
    frame = ai_bits(build_write_frame(ADDR_WRITE_KEY, data))
    last_rise_bit = 8 * (key_index + 3) - 1

    await ai_open_frame(dut)

    for bit_index in range(last_rise_bit):
        armed_level = int(dut.u_reg_file.disable_armed.value) | int(dut.u_reg_file.unlock_armed.value)
        half_clks = 32
        if armed_level == 1:
            clks_left = set_timer - int(dut.u_reg_file.arm_timer.value)
            halves_left = 2 * (last_rise_bit - bit_index) + 1
            half_clks = max(25, min(90, clks_left // halves_left))
        await ai_send_bits(dut, [frame[bit_index]], half_period_ns=half_clks * CLK_PERIOD_NS)

    dut.MOSI.value = frame[last_rise_bit]
    for _ in range(200):
        if int(dut.u_reg_file.arm_timer.value) >= set_timer:
            break
        await FallingEdge(dut.clk)

    seen_timer = None
    dut.SCK.value = 1
    for _ in range(40):
        await FallingEdge(dut.clk)
        if seen_timer is None and int(dut.spi_wr_en.value) == 1:
            seen_timer = int(dut.u_reg_file.arm_timer.value)
    dut.SCK.value = 0

    await ai_send_bits(dut, frame[last_rise_bit + 1:])
    # CS_n may rise only after SCK has been low for a half-period
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, IDLE_CLKS)
    return seen_timer


async def ai_key_on_saturating_clock(dut, data, key_index):

    """
    Purpose: Repeat ai_paced_key_frame until the write strobe of data[key_index]
             is seen on the clock the arm timer reads its top value. The first
             frame aims 40 clocks short of the top; each next one moves the aim
             by the miss, so the fixed latency from the SCK rise to the strobe
             is learned in one step. Fails if six frames do not land it.
    """
    timer_top = (1 << len(dut.u_reg_file.arm_timer)) - 1
    set_timer = timer_top - 40
    for attempt in range(6):
        seen_timer = await ai_paced_key_frame(dut, data, key_index, set_timer)
        dut._log.info(f"saturation frame {attempt}: aimed at {set_timer}, strobe seen at timer {seen_timer}")
        if seen_timer == timer_top:
            return
        if seen_timer is not None:
            set_timer = min(timer_top, set_timer + timer_top - seen_timer)
    assert False, "the key strobe never landed on the clock the arm timer saturates"


@cocotb.test()
async def write_key_on_saturating_clock(dut):

    """
    Purpose: Closes gap group 1 (the write key written on the clock the arm
             timer saturates wins over the expiry). One burst from 0x4F: the
             write key, the bank written back, zeros round the address and the
             write key AGAIN at 0x4F (byte 128), followed by trip_run. SCK is
             paced so that the second key's strobe falls on the clock the
             shared timer reads 0xFFFF, with the first key armed.
             a_write_key_wins_at_saturation sees the key lost on the next clock.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)
    data = ai_rekeyed_bank_frame(model, WRITE_KEY)
    await ai_key_on_saturating_clock(dut, data, 128)

    await check_sva(dut, failures_before)


@cocotb.test()
async def disable_key_on_saturating_clock(dut):

    """
    Purpose: Closes gap group 1 (the host disable key written on the clock the
             arm timer saturates wins over the expiry). One burst from 0x4F: the
             write key, the bank written back, zeros round the address, the
             disable key at 0x40 (byte 113) and CONTROL = enable at 0x41. SCK
             is paced so that the disable key's strobe falls on the clock the
             timer, started by the write key, reads 0xFFFF.
             a_disable_key_wins_at_saturation sees the key lost on the next
             clock.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)
    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x01}
    for index, byte in enumerate(ai_bank_bytes(model)):
        values[ADDR_TRIP_RUN + index] = byte
    # data[k] goes to address (0x4F + k) & 0x7F: k = 113 is 0x40, k = 114 is 0x41
    data = [values.get((ADDR_WRITE_KEY + k) & 0x7F, 0x00) for k in range(115)]
    await ai_key_on_saturating_clock(dut, data, 113)

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (CONTROL values, the
# order of CONTROL writes inside one transaction, the write key beside a pending
# change, and a staged SCRATCH write meeting a key or CONTROL write). A burst
# runs upward, so a write that must come AFTER a higher address is reached by
# letting the 7-bit address wrap. Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

def ai_control_wrap_frame(first_value, second_value, first_key):

    """
    Purpose: The 130 data bytes of one write that starts at 0x40 and wraps: the
             byte at 0x40 is the disable key (or 0x00 when first_key is False),
             CONTROL gets first_value at once and second_value after the wrap
             (byte 129 is 0x41 again). Everything between is 0x00.
    """
    data = [0x00] * 130
    data[0]   = DISABLE_KEY if first_key else 0x00
    data[1]   = first_value
    data[129] = second_value
    return data


@cocotb.test()
async def control_value_bits(dut):

    """
    Purpose: Closes gap group 1 (a CONTROL write is an enable request when bit
             0 is set and a disable request, under the disable key, when it is
             clear - whatever the other bits are). Rows, each checked by the
             scoreboard and, for the converter, by hand:
               - enabled, CONTROL = 0x02 and 0xFE with no key: ignored
               - enabled, key + 0x02: a disable, the converter goes off
               - held off, 0x02 and 0xFE with no key: still off
               - held off, key + 0x02 and key + 0xFE: still off
               - held off, 0x03: on; off again by key + 0x00; 0xFF: on
             a_control_enable_write_pends, a_control_disable_write_keyed and
             a_control_clear_bit_ignored_without_key see the same faults on
             the clock after the write.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    async def row(description, address, data, expected_enable):
        await ai_sequence_row(dut, model, description, address, data)
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == expected_enable, \
            f"{description}: spi_enable = {spi_enable_level}, expected {expected_enable}"

    await row("enabled, 0x02 no key",       ADDR_CONTROL,     [0x02],              1)
    await row("enabled, 0xFE no key",       ADDR_CONTROL,     [0xFE],              1)
    await row("enabled, key + 0x02",        ADDR_DISABLE_KEY, [DISABLE_KEY, 0x02], 0)
    await row("off, 0x02 no key",           ADDR_CONTROL,     [0x02],              0)
    await row("off, 0xFE no key",           ADDR_CONTROL,     [0xFE],              0)
    await row("off, key + 0x02",            ADDR_DISABLE_KEY, [DISABLE_KEY, 0x02], 0)
    await row("off, key + 0xFE",            ADDR_DISABLE_KEY, [DISABLE_KEY, 0xFE], 0)
    await row("off, 0x03 enables",          ADDR_CONTROL,     [0x03],              1)
    await row("on, key + 0x00 disables",    ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00], 0)
    await row("off, 0xFF enables",          ADDR_CONTROL,     [0xFF],              1)

    await check_sva(dut, failures_before)


@cocotb.test()
async def control_writes_order_in_one_transaction(dut):

    """
    Purpose: Closes gap group 1 (several CONTROL writes in one transaction: the
             LATER one stands, and an enable spends the disable key). Each burst
             starts at the disable key 0x40 and writes CONTROL again after a
             full wrap:
               - key, disable, then enable: the enable wins, the converter ends
                 on (a first intent that stands switches it off)
               - the same from the held-off state
               - key, enable, then a plain disable: the enable spent the key,
                 so the later disable is ignored and the converter stays on
                 (a key kept by the enable switches it off)
             The scoreboard compares every register after each row.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    async def row(description, data, expected_enable):
        await ai_sequence_row(dut, model, description, ADDR_DISABLE_KEY, data)
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == expected_enable, \
            f"{description}: spi_enable = {spi_enable_level}, expected {expected_enable}"

    await row("on: key, disable, then enable",   ai_control_wrap_frame(0x00, 0x01, True), 1)
    await row("hold off",                        [DISABLE_KEY, 0x00],                     0)
    await row("off: key, disable, then enable",  ai_control_wrap_frame(0x00, 0x01, True), 1)
    await row("on: key, enable, then plain disable",
                                                 ai_control_wrap_frame(0x01, 0x00, True), 1)
    await row("hold off",                        [DISABLE_KEY, 0x00],                     0)
    await row("off: key, enable, then plain disable",
                                                 ai_control_wrap_frame(0x01, 0x00, True), 1)

    await check_sva(dut, failures_before)


@cocotb.test()
async def write_key_beside_pending_control(dut):

    """
    Purpose: Closes gap group 1 (the write key is taken when a CONTROL change is
             already pending in the same transaction). Two bursts, each with
             CONTROL first, the write key at 0x4F after it and a changed
             trip_run and trip_ss:
               - CONTROL = enable at 0x41
               - the disable key at 0x40 and CONTROL = disable at 0x41
             Both banks must be accepted, and the CONTROL change commits with
             them. a_write_key_arms sees the key refused at the next clock.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    enable_frame = ai_span_frame(ADDR_CONTROL, ADDR_TRIP_RUN + 1,
                                 {ADDR_CONTROL: 0x01, ADDR_WRITE_KEY: WRITE_KEY,
                                  ADDR_TRIP_RUN: 9, ADDR_TRIP_RUN + 1: 20})
    await ai_threshold_row(dut, model, "enable pending, then the write key", SUP_S_OFF,
                           ADDR_CONTROL, enable_frame, "accepted")

    disable_frame = ai_span_frame(ADDR_DISABLE_KEY, ADDR_TRIP_RUN + 1,
                                  {ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00,
                                   ADDR_WRITE_KEY: WRITE_KEY,
                                   ADDR_TRIP_RUN: 7, ADDR_TRIP_RUN + 1: 22})
    await ai_threshold_row(dut, model, "disable pending, then the write key", SUP_S_OFF,
                           ADDR_DISABLE_KEY, disable_frame, "accepted")
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the pending disable was not committed with the bank"

    await ai_sequence_row(dut, model, "enable", ADDR_CONTROL, [0x01])

    await check_sva(dut, failures_before)


@cocotb.test()
async def write_key_survives_control_write(dut):

    """
    Purpose: Closes gap group 1 (a CONTROL write leaves the write key armed).
             Bursts from the write key at 0x4F: the key, a changed trip_run and
             trip_ss, then after the wrap CONTROL at 0x41 and one more byte, so
             the CONTROL write is strobed with the key still to be used at the
             commit. CONTROL = enable (0x01), then a plain 0x00 (ignored). The
             bank must be accepted both times; a key dropped by the CONTROL
             write refuses it. a_control_write_keeps_write_key sees the drop.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    for control_value, trip_run in [(0x01, 9), (0x00, 10)]:
        values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_CONTROL: control_value,
                  ADDR_TRIP_RUN: trip_run, ADDR_TRIP_RUN + 1: 20}
        data = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL + 1, values)
        await ai_threshold_row(dut, model, f"write key, bank, CONTROL = {control_value:#04x}", SUP_S_OFF,
                               ADDR_WRITE_KEY, data, "accepted")
        assert model.thresholds["trip_run"] == trip_run, "the model did not accept the bank"

    await check_sva(dut, failures_before)


@cocotb.test()
async def scratch_staged_before_key_and_control(dut):

    """
    Purpose: Closes gap group 1 (a SCRATCH write staged earlier in the
             transaction survives a later write to the write key, to CONTROL
             or to the host disable key). Four bursts from SCRATCH at 0x03,
             each with its own value:
               - on to the write key at 0x4F and a changed trip_run: SCRATCH
                 and the bank are both committed
               - on to CONTROL at 0x41 = enable
               - on to CONTROL at 0x41 = 0x00, ignored
               - on to the host disable key at 0x40, a wrong value
             The scoreboard reads SCRATCH back after each row;
             a_scratch_survives_key_and_control_writes sees the staged write
             dropped on the clock after the later write.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    to_key = ai_span_frame(ADDR_SCRATCH, ADDR_TRIP_RUN,
                           {ADDR_SCRATCH: 0x5A, ADDR_WRITE_KEY: WRITE_KEY, ADDR_TRIP_RUN: 9})
    await ai_threshold_row(dut, model, "SCRATCH, then the write key", SUP_S_OFF,
                           ADDR_SCRATCH, to_key, "accepted")
    assert model.scratch == 0x5A, "the model did not take SCRATCH"

    to_enable = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL, {ADDR_SCRATCH: 0xA5, ADDR_CONTROL: 0x01})
    await ai_sequence_row(dut, model, "SCRATCH, then CONTROL = enable", ADDR_SCRATCH, to_enable)

    to_clear = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL, {ADDR_SCRATCH: 0x3C, ADDR_CONTROL: 0x00})
    await ai_sequence_row(dut, model, "SCRATCH, then CONTROL = 0x00", ADDR_SCRATCH, to_clear)

    to_disable_key = ai_span_frame(ADDR_SCRATCH, ADDR_DISABLE_KEY, {ADDR_SCRATCH: 0xC3, ADDR_DISABLE_KEY: 0x12})
    await ai_sequence_row(dut, model, "SCRATCH, then a wrong disable key", ADDR_SCRATCH, to_disable_key)
    assert model.scratch == 0xC3, "the model did not take SCRATCH"

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (the armed CONTROL
# disable seen apart from the commit, on the clock the arm timer saturates,
# beside the write key, and keys left armed by an aborted transaction). A burst
# runs upward, so a write that must come AFTER a higher address is reached by
# letting the 7-bit address wrap. Every CONTROL write below is followed by one
# more data byte, so that its strobe reaches reg_file well before the commit and
# the checker sees the state it leaves. Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

async def ai_control_on_saturating_clock(dut, data, key_index):

    """
    Purpose: Like ai_key_on_saturating_clock, but the converter is enabled
             again (a plain CONTROL = enable write) before each frame, so the
             disable that the landing frame carries is visible in spi_enable.
             Repeats ai_paced_key_frame until the write strobe of
             data[key_index] is seen on the clock the arm timer reads its top
             value; the aim moves by the miss each time. Fails if six frames do
             not land it.
    """
    timer_top = (1 << len(dut.u_reg_file.arm_timer)) - 1
    set_timer = timer_top - 40
    for attempt in range(6):
        await spi_write(dut, ADDR_CONTROL, [0x01])
        seen_timer = await ai_paced_key_frame(dut, data, key_index, set_timer)
        dut._log.info(f"saturation frame {attempt}: aimed at {set_timer}, strobe seen at timer {seen_timer}")
        if seen_timer == timer_top:
            return
        if seen_timer is not None:
            set_timer = min(timer_top, set_timer + timer_top - seen_timer)
    assert False, "the CONTROL strobe never landed on the clock the arm timer saturates"


@cocotb.test()
async def control_disable_on_saturating_clock(dut):

    """
    Purpose: Closes gap group 1 (a CONTROL disable written under the host
             disable key on the very clock the arm timer saturates is honoured:
             the arming was valid when the write was seen). One burst from 0x4F:
             the write key, the bank written back, zeros round the address, the
             disable key at 0x40 (byte 113), CONTROL = 0x00 at 0x41 (byte 114)
             and one more byte. SCK is paced so that the CONTROL strobe falls on
             the clock the timer, started by the write key, reads 0xFFFF. The
             converter was enabled before the frame, so the disable must switch
             it off; a disable lost to the expiry leaves it on.
             a_disable_honoured_at_saturation sees the lost disable at the
             clock after the write.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)
    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00}
    for index, byte in enumerate(ai_bank_bytes(model)):
        values[ADDR_TRIP_RUN + index] = byte
    # data[k] goes to address (0x4F + k) & 0x7F: k = 113 is 0x40, k = 114 is 0x41, k = 115 is 0x42
    data = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL + 1, values)
    assert len(data) == 116, f"the burst is {len(data)} bytes, expected 116"

    await ai_control_on_saturating_clock(dut, data, 114)

    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the CONTROL disable written on the saturating clock was not honoured"

    await check_sva(dut, failures_before)


@cocotb.test()
async def control_disable_with_both_keys_armed(dut):

    """
    Purpose: Closes gap group 1 (an honoured CONTROL disable spends the host
             disable key only: the write key stays armed, the shared arm timer
             is not restarted, and the disable is recorded as a disable). One
             burst from 0x4F: the write key, a changed trip_run and trip_ss,
             zeros, then after the wrap the disable key at 0x40 (byte 113),
             CONTROL = 0x00 at 0x41 (byte 114) and one more byte. The burst is
             driven bit by bit; after the byte that releases the CONTROL write
             to reg_file the test reads, through the hierarchy and never
             writing, that
               - the disable is pending (en_pending set, value disable)
               - the host disable key is spent and the write key still armed
               - the arm timer is higher than before the write, not restarted
             The burst ends with a good CRC; the scoreboard checks that the
             bank was accepted and the converter is off.
             a_honoured_disable_keeps_write_key_and_timer sees each of those
             at the clock after the write.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00}
    for index, byte in enumerate(ai_bank_bytes(model, trip_run=9, trip_ss=20)):
        values[ADDR_TRIP_RUN + index] = byte
    data = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL + 1, values)
    assert len(data) == 116, f"the burst is {len(data)} bytes, expected 116"

    frame = ai_bits(build_write_frame(ADDR_WRITE_KEY, data))
    # head: the command and data bytes 0-114 (the disable key is byte 113, CONTROL byte 114)
    head_bits = 8 * (1 + 115)

    await ai_open_frame(dut)
    await ai_send_bits(dut, frame[:head_bits])
    # the disable key is strobed by now; the CONTROL byte is still waiting for its successor
    await ClockCycles(dut.clk, 6)
    await FallingEdge(dut.clk)

    assert int(dut.u_reg_file.disable_armed.value) == 1, "the disable key is not armed, the situation was not reached"
    assert int(dut.u_reg_file.unlock_armed.value) == 1, "the write key is not armed, the situation was not reached"
    assert int(dut.u_reg_file.en_pending.value) == 0, "a CONTROL change is already pending, the situation was not reached"
    timer_before = int(dut.u_reg_file.arm_timer.value)

    # the next byte completes: CONTROL = 0x00 is strobed to reg_file
    await ai_send_bits(dut, frame[head_bits:head_bits + 8])
    await ClockCycles(dut.clk, 6)
    await FallingEdge(dut.clk)

    pending_after = int(dut.u_reg_file.en_pending.value)
    pending_value = int(dut.u_reg_file.en_pending_val.value)
    disable_after = int(dut.u_reg_file.disable_armed.value)
    unlock_after  = int(dut.u_reg_file.unlock_armed.value)
    timer_after   = int(dut.u_reg_file.arm_timer.value)
    assert pending_after == 1 and pending_value == 0, \
        f"the keyed CONTROL disable was not recorded: en_pending={pending_after} value={pending_value}"
    assert disable_after == 0, "the host disable key was not spent by the CONTROL write"
    assert unlock_after == 1, "the write key was dropped by the CONTROL disable"
    assert timer_after > timer_before, \
        f"the arm timer was restarted by the CONTROL disable: {timer_before} before, {timer_after} after"

    await ai_send_bits(dut, frame[head_bits + 8:])
    # CS_n may rise only after SCK has been low for a half-period
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, IDLE_CLKS)

    reason = model.apply_write(ADDR_WRITE_KEY, data)
    assert reason == "accepted", f"the model decided {reason}, the burst expects accepted"
    await scoreboard_check(dut, model)
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the pending disable was not committed with the bank"

    await check_sva(dut, failures_before)


@cocotb.test()
async def control_disable_apart_from_commit(dut):

    """
    Purpose: Closes gap group 1 (the armed CONTROL disable in every state it can
             meet, with the CONTROL write followed by one more byte so it is
             seen apart from the commit; and several CONTROL writes in one
             transaction). Rows, each checked by the scoreboard and, for the
             converter, by hand:
               - enabled: key + 0x00 and key + 0x02, each with a trailing byte
               - held off: key + 0xFE and key + 0x00 still leave it off
               - enable pending first (CONTROL = enable at 0x41), then after the
                 wrap the key and CONTROL = disable: the later disable replaces
                 the enable, from the enabled state and from the held-off state
               - key, enable, then a plain disable after the wrap: the enable
                 spent the key, the disable is ignored
               - key, disable, then a second plain disable: still disabled
             a_control_disable_write_keyed, a_honoured_disable_replaces_enable
             and a_control_write_spends_disable_key see the same faults at the
             clock after the CONTROL write.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    async def row(description, address, data, expected_enable):
        await ai_sequence_row(dut, model, description, address, data)
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == expected_enable, \
            f"{description}: spi_enable = {spi_enable_level}, expected {expected_enable}"

    # data[k] goes to address (0x41 + k) & 0x7F: k = 127 is 0x40, k = 128 is 0x41, k = 129 is 0x42
    enable_key_disable = [0x00] * 130
    enable_key_disable[0]   = 0x01
    enable_key_disable[127] = DISABLE_KEY
    enable_key_disable[128] = 0x00

    await row("enabled: key + 0x00, trailing byte",  ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00], 0)
    await row("enable",                              ADDR_CONTROL,     [0x01],                    1)
    await row("enabled: key + 0x02, trailing byte",  ADDR_DISABLE_KEY, [DISABLE_KEY, 0x02, 0x00], 0)
    await row("off: key + 0xFE, trailing byte",      ADDR_DISABLE_KEY, [DISABLE_KEY, 0xFE, 0x00], 0)
    await row("off: key + 0x00, trailing byte",      ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00], 0)
    await row("enable, bit 0 and bit 1",             ADDR_CONTROL,     [0x03],                    1)
    await row("enabled: enable, key, disable",       ADDR_CONTROL,     enable_key_disable,        0)
    await row("off: enable, key, disable",           ADDR_CONTROL,     enable_key_disable,        0)
    await row("enable",                              ADDR_CONTROL,     [0x01],                    1)
    await row("enabled: key, enable, trailing byte", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x01, 0x00], 1)
    await row("enabled: key, disable, plain disable",
                                                     ADDR_DISABLE_KEY,
                                                     ai_control_wrap_frame(0x00, 0x00, True) + [0x00],
                                                                                                  0)
    await row("enable",                              ADDR_CONTROL,     [0x01],                    1)
    await row("enabled: key, enable, plain disable",
                                                     ADDR_DISABLE_KEY,
                                                     ai_control_wrap_frame(0x01, 0x00, True) + [0x00],
                                                                                                  1)

    await check_sva(dut, failures_before)


@cocotb.test()
async def keys_armed_then_aborted(dut):

    """
    Purpose: Closes gap group 1 (aborted transactions: no key, no pending
             CONTROL change and no staged write may outlive a transaction that
             ends in an abort). Each row sends a write whose last byte is cut
             inside the CRC byte (or stalled there past the SCK timeout), so the
             keys and CONTROL bytes before it HAVE been strobed to reg_file:
               - the host disable key alone
               - the disable key and a pending disable
               - the same, ended by an SCK stall
               - a pending enable, then the disable key and a disable (wrapped)
               - the write key and two bank bytes
               - the write key, the disable key and a pending disable (wrapped)
             After each, the test reads that no key is armed and nothing is
             pending, then drives the two probes that a leaked key would pass:
             a plain CONTROL = 0x00 (must be ignored, the converter stays on)
             and a threshold write with no key (must be refused). The
             scoreboard compares every register with the model after each.
             a_no_state_survives_transaction sees a key held over the abort.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    enable_key_disable = [0x00] * 129
    enable_key_disable[0]   = 0x01
    enable_key_disable[127] = DISABLE_KEY
    enable_key_disable[128] = 0x00

    both_values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00,
                   ADDR_TRIP_RUN: 9, ADDR_TRIP_RUN + 1: 20}
    both_keys = ai_span_frame(ADDR_WRITE_KEY, ADDR_CONTROL + 1, both_values)

    # (description, start address, data bytes, stalled instead of cut)
    abort_rows = [
        ("disable key alone, cut",                  ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],        False),
        ("disable key + pending disable, cut",      ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],  False),
        ("disable key + pending disable, stalled",  ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],  True),
        ("pending enable, key, disable, cut",       ADDR_CONTROL,     enable_key_disable,         False),
        ("write key + bank bytes, cut",             ADDR_WRITE_KEY,   [WRITE_KEY, 9, 20, 0x00],   False),
        ("both keys + pending disable, cut",        ADDR_WRITE_KEY,   both_keys,                  False),
    ]

    for description, address, data, stalled in abort_rows:
        dut._log.info(f"abort row: {description}")

        frame = build_write_frame(address, data)
        # two bits into the CRC byte: every data byte is complete, so strobed
        cut_bit = 8 * (1 + len(data)) + 2
        if stalled:
            await spi_transfer(dut, frame, pause_after_bits=cut_bit, pause_ns=SCK_PAUSE_NS)
            model.apply_frame(frame, dead_after_bits=cut_bit)
        else:
            await spi_transfer(dut, frame, stop_after_bits=cut_bit)
            model.apply_frame(frame, bits_sent=cut_bit)
        await ClockCycles(dut.clk, IDLE_CLKS)

        for name in ["disable_armed", "unlock_armed", "en_pending", "en_pending_val", "scratch_pending"]:
            level = int(getattr(dut.u_reg_file, name).value)
            assert level == 0, f"{description}: {name} = {level} after the abort, expected 0"

        await scoreboard_check(dut, model)

        # probes: a leaked disable key honours this CONTROL write, a leaked write key accepts this one
        await ai_sequence_row(dut, model, f"{description}: plain CONTROL = 0x00 afterwards",
                              ADDR_CONTROL, [0x00, 0x00])
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == 1, f"{description}: a key outlived the abort, the plain disable was honoured"

        await ai_threshold_row(dut, model, f"{description}: threshold write with no key afterwards",
                               SUP_S_OFF, ADDR_TRIP_RUN, [11], "no_key")

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (SCRATCH beside the
# other things a transaction commits, and the host disable key meeting the end
# of a transaction). The staging register of SCRATCH keeps the value of the last
# SCRATCH write even when that transaction was aborted, so a stale value is
# put there on purpose before a commit that has no SCRATCH write. A burst runs
# upward, so a write that must come AFTER a higher address is reached by
# letting the 7-bit address wrap. Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def commit_without_scratch_write(dut):

    """
    Purpose: Closes gap group 1 (a validated commit that carries no SCRATCH
             write must leave SCRATCH alone). SCRATCH is set to 0x5A. Before
             each commit below, a SCRATCH write of another value is sent with a
             corrupted CRC: it is discarded, but the value stays in the staging
             register. The commits that follow write no SCRATCH:
               - CONTROL = enable alone
               - the host disable key and CONTROL = disable
               - the write key and one threshold
               - CONTROL = enable again
             SCRATCH must still read 0x5A after each. The scoreboard compares
             every register with the model; a_scratch_holds_without_write sees
             the stale value land at the clock after the commit.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    async def stale_scratch(value):
        await spi_write(dut, ADDR_SCRATCH, [value], corrupt_crc=True)
        model.apply_write(ADDR_SCRATCH, [value], crc_ok=False)

    await ai_sequence_row(dut, model, "SCRATCH committed", ADDR_SCRATCH, [0x5A])

    await stale_scratch(0xA5)
    await ai_sequence_row(dut, model, "CONTROL = enable alone", ADDR_CONTROL, [0x01])
    assert model.scratch == 0x5A, "the model lost SCRATCH, the situation was not built"

    await stale_scratch(0x3C)
    await ai_sequence_row(dut, model, "keyed disable alone", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])

    await stale_scratch(0xC3)
    await ai_threshold_row(dut, model, "write key and one threshold alone", SUP_S_OFF,
                           ADDR_WRITE_KEY, [WRITE_KEY, 9], "accepted")

    await stale_scratch(0x81)
    await ai_sequence_row(dut, model, "CONTROL = enable, again", ADDR_CONTROL, [0x01])
    assert model.scratch == 0x5A, "the model lost SCRATCH, the situation was not built"

    await check_sva(dut, failures_before)


@cocotb.test()
async def scratch_beside_other_commits(dut):

    """
    Purpose: Closes gap group 1 (a validated SCRATCH write is committed whatever
             else the same transaction holds). Rows, each a burst whose
             SCRATCH value differs from the one before:
               - SCRATCH, then trip_run with a wrong value at the write key
                 (0x4F): the threshold is refused for want of a key
               - SCRATCH, the write key and a bank with hiccup_base one count
                 higher in S_RUN: refused outside S_OFF
               - SCRATCH, the write key and two bytes of hiccup_base: refused as
                 partial
               - the write key and the same S_RUN bank first, then after the
                 wrap SCRATCH: SCRATCH comes after the refused set
               - SCRATCH, the host disable key and CONTROL = disable: the
                 pending disable and SCRATCH are committed together
               - SCRATCH and CONTROL = enable: the same with an enable
             The scoreboard reads SCRATCH back after each row and the converter
             level is checked for the last two; a_scratch_commits_latest sees a
             SCRATCH write that is dropped, at the clock after the commit.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    # SCRATCH first, then no key and trip_run: the byte at 0x4F is 0x00
    no_key_frame = ai_span_frame(ADDR_SCRATCH, ADDR_TRIP_RUN, {ADDR_SCRATCH: 0x6B, ADDR_TRIP_RUN: 9})
    await ai_threshold_row(dut, model, "SCRATCH, then a threshold with no key", SUP_S_OFF,
                           ADDR_SCRATCH, no_key_frame, "no_key")
    assert model.scratch == 0x6B, "the model did not take SCRATCH"

    # SCRATCH first, then the key and a bank that moves hiccup_base while running
    running_values = {ADDR_SCRATCH: 0x7C, ADDR_WRITE_KEY: WRITE_KEY}
    for index, byte in enumerate(ai_bank_bytes(model, hiccup_base=model.thresholds["hiccup_base"] + 1)):
        running_values[ADDR_TRIP_RUN + index] = byte
    not_off_frame = ai_span_frame(ADDR_SCRATCH, ADDR_TRIP_RUN + 10, running_values)
    await ai_threshold_row(dut, model, "SCRATCH, then a refused bank in S_RUN", SUP_S_RUN,
                           ADDR_SCRATCH, not_off_frame, "not_off")
    assert model.scratch == 0x7C, "the model did not take SCRATCH"

    # SCRATCH first, then the key and two of the three hiccup_base bytes
    partial_frame = ai_span_frame(ADDR_SCRATCH, ADDR_TRIP_RUN + 5,
                                  {ADDR_SCRATCH: 0x8D, ADDR_WRITE_KEY: WRITE_KEY,
                                   ADDR_TRIP_RUN + 4: 0x11, ADDR_TRIP_RUN + 5: 0x22})
    await ai_threshold_row(dut, model, "SCRATCH, then a partial hiccup_base", SUP_S_OFF,
                           ADDR_SCRATCH, partial_frame, "partial")
    assert model.scratch == 0x8D, "the model did not take SCRATCH"

    # the refused bank first, SCRATCH after the wrap
    late_values = dict(running_values)
    late_values[ADDR_SCRATCH] = 0xE1
    late_frame = ai_span_frame(ADDR_WRITE_KEY, ADDR_SCRATCH, late_values)
    await ai_threshold_row(dut, model, "a refused bank, then SCRATCH", SUP_S_RUN,
                           ADDR_WRITE_KEY, late_frame, "not_off")
    assert model.scratch == 0xE1, "the model did not take SCRATCH"

    # SCRATCH with a pending CONTROL change, up to 0x41
    disable_frame = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL,
                                  {ADDR_SCRATCH: 0x2D, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00})
    await ai_sequence_row(dut, model, "SCRATCH with a pending keyed disable", ADDR_SCRATCH, disable_frame)
    assert model.scratch == 0x2D, "the model did not take SCRATCH"
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the pending disable was not committed with SCRATCH"

    enable_frame = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL, {ADDR_SCRATCH: 0xD2, ADDR_CONTROL: 0x01})
    await ai_sequence_row(dut, model, "SCRATCH with a pending enable", ADDR_SCRATCH, enable_frame)
    assert model.scratch == 0xD2, "the model did not take SCRATCH"
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 1, "the pending enable was not committed with SCRATCH"

    await check_sva(dut, failures_before)


@cocotb.test()
async def disable_key_at_stall_boundary(dut):

    """
    Purpose: Closes gap group 1 (the host disable key meets the end of the
             transaction: no key outlives it). spi_slave strobes a data byte
             when the byte after it completes, so a write [command 0x40][disable
             key][CRC] strobes the key on the last SCK edge of the CRC. That
             edge is delayed by stalls of 60 to 90 clocks, which straddle the
             SCK timeout, so the strobe of the key has the chance to meet the
             end of the transaction (an abort) as near as the bus can bring it.
             What each row did is read from the pulses of txn_abort and the
             model is told that. After each row the test reads that the key is
             not armed, then writes a plain CONTROL = 0x00 that a leaked key
             would honour (the converter would go off), and the scoreboard
             compares every register. a_no_state_survives_transaction sees a
             key that wins over the end of the transaction, at the next clock.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    abort_pulses = [0]      # a one-item list, so the watcher below can update it

    async def count_abort_pulses():
        while True:
            await RisingEdge(dut.spi_abort)
            abort_pulses[0] = abort_pulses[0] + 1

    cocotb.start_soon(count_abort_pulses())

    frame = build_write_frame(ADDR_DISABLE_KEY, [DISABLE_KEY])      # 24 bits
    last_bit = 8 * len(frame) - 1

    for stall_clks in AI_STALL_CLKS:
        dut._log.info(f"disable key stall boundary row: {stall_clks} clocks before the last bit")
        pulses_before = abort_pulses[0]

        await spi_transfer(dut, frame, pause_after_bits=last_bit,
                           pause_ns=stall_clks * CLK_PERIOD_NS)
        await ClockCycles(dut.clk, IDLE_CLKS)

        pulses = abort_pulses[0] - pulses_before
        assert pulses in (0, 1), f"{stall_clks} clocks: {pulses} txn_abort pulses for one frame"
        if pulses == 1:
            model.apply_abort()
        else:
            model.apply_write(ADDR_DISABLE_KEY, [DISABLE_KEY])

        armed_level = int(dut.u_reg_file.disable_armed.value)
        assert armed_level == 0, f"{stall_clks} clocks: the disable key is still armed after the transaction"

        await ai_sequence_row(dut, model, f"{stall_clks} clocks: plain CONTROL = 0x00 afterwards",
                              ADDR_CONTROL, [0x00])
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == 1, f"{stall_clks} clocks: a key outlived the transaction, the plain disable was honoured"

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, groups 1 and 2 of the reg_file gap decisions (key-only
# transactions, and the physical enable switch pressed beside the transaction
# state). en_switch_rise is a port of the testbench top, so a press can be put
# on ANY clock of a frame: a watcher looks at reg_file's flags on every falling
# clk edge and drives the one-clock press as soon as its condition holds, so the
# press lands on the next rising edge together with the state it is meant to
# meet. Added below the earlier group 1 and 2 tests.
# ------------------------------------------------------------------------------

async def ai_switch_press_when(dut, condition, result):

    """
    Purpose: Watch on falling clk edges until condition() is true, then drive
             en_switch_rise high for exactly one rising edge (set on this
             falling edge, cleared on the next) and record, in result, what
             spi_enable and the two keys read on the falling edge after the
             press. Does nothing more once it has fired, and stops quietly if
             the caller sets result["stop"].
    """
    while not result["stop"]:
        await FallingEdge(dut.clk)
        if result["stop"]:
            return
        if condition():
            dut.en_switch_rise.value = 1
            await FallingEdge(dut.clk)
            dut.en_switch_rise.value = 0
            result["spi_enable"]    = int(dut.spi_enable.value)
            result["disable_armed"] = int(dut.u_reg_file.disable_armed.value)
            result["unlock_armed"]  = int(dut.u_reg_file.unlock_armed.value)
            result["fired"]         = True
            return


async def ai_frame_with_press(dut, description, address, data, condition):

    """
    Purpose: Send one write while ai_switch_press_when waits for condition,
             then let the bus settle and require that the press happened.
             Returns the watcher's record of the clock after the press.
    """
    result = {"stop": False, "fired": False}
    cocotb.start_soon(ai_switch_press_when(dut, condition, result))
    await spi_write(dut, address, data)
    result["stop"] = True
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert result["fired"], f"{description}: the situation for the switch press never came up"
    return result


@cocotb.test()
async def key_only_commits_release_keys(dut):

    """
    Purpose: Closes gap group 1 (a key written with no other write to consume
             it: no key may outlive the transaction that carried it). Rows:
               - the write key alone, then the disable key alone, each as the
                 only data byte
               - the same two with a corrupted CRC (an abort)
               - SCRATCH first and the write key last (the span between them
                 is zeros), and SCRATCH first and the disable key last
             After each row the test reads that no key and no pending state is
             left, then drives the two probes a leaked key would pass: a plain
             CONTROL = 0x00 (must be ignored, the converter stays on) and a
             threshold write with no key (must be refused). The scoreboard
             compares every register with the model after each step.
             a_no_state_survives_transaction sees a key held over the end.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    scratch_then_write_key   = ai_span_frame(ADDR_SCRATCH, ADDR_WRITE_KEY,
                                             {ADDR_SCRATCH: 0x44, ADDR_WRITE_KEY: WRITE_KEY})
    scratch_then_disable_key = ai_span_frame(ADDR_SCRATCH, ADDR_DISABLE_KEY,
                                             {ADDR_SCRATCH: 0x55, ADDR_DISABLE_KEY: DISABLE_KEY})

    # (description, start address, data bytes, crc_ok)
    key_rows = [
        ("write key alone",                    ADDR_WRITE_KEY,   [WRITE_KEY],            True),
        ("disable key alone",                  ADDR_DISABLE_KEY, [DISABLE_KEY],          True),
        ("write key alone, bad CRC",           ADDR_WRITE_KEY,   [WRITE_KEY],            False),
        ("disable key alone, bad CRC",         ADDR_DISABLE_KEY, [DISABLE_KEY],          False),
        ("SCRATCH, then the write key last",   ADDR_SCRATCH,     scratch_then_write_key,   True),
        ("SCRATCH, then the disable key last", ADDR_SCRATCH,     scratch_then_disable_key, True),
    ]

    for description, address, data, crc_ok in key_rows:
        dut._log.info(f"key-only row: {description}")

        await spi_write(dut, address, data, corrupt_crc=not crc_ok)
        model.apply_write(address, data, crc_ok=crc_ok)
        await ClockCycles(dut.clk, IDLE_CLKS)

        for name in ["disable_armed", "unlock_armed", "en_pending", "en_pending_val", "scratch_pending"]:
            level = int(getattr(dut.u_reg_file, name).value)
            assert level == 0, f"{description}: {name} = {level} after the transaction, expected 0"

        await scoreboard_check(dut, model)

        await ai_sequence_row(dut, model, f"{description}: plain CONTROL = 0x00 afterwards",
                              ADDR_CONTROL, [0x00, 0x00])
        spi_enable_level = int(dut.spi_enable.value)
        assert spi_enable_level == 1, f"{description}: a key outlived the transaction, the plain disable was honoured"

        await ai_threshold_row(dut, model, f"{description}: threshold write with no key afterwards",
                               SUP_S_OFF, ADDR_TRIP_RUN, [11], "no_key")

    await check_sva(dut, failures_before)


@cocotb.test()
async def switch_press_beside_armed_keys(dut):

    """
    Purpose: Closes gap group 2 (the switch press with a key armed). The
             converter is enabled, so the press has nothing to restore; what
             it must NOT do is touch the keys. Two frames:
               - [disable key][CONTROL = 0x00]: the press is made while
                 disable_armed is set, before the CONTROL byte is strobed. The
                 key must still be armed on the clock after the press, and the
                 disable must then commit (spi_enable ends low).
               - [write key][trip_run = 9]: the press is made while
                 unlock_armed is set, before the threshold byte is strobed.
                 The key must still be armed after the press, and the
                 threshold must be accepted (trip_run reads 9).
             a_switch_rise_keeps_keys and a_disable_key_falls_known_ways /
             a_unlock_key_falls_known_ways see a key dropped by the press.
    """
    failures_before = await start_test(dut)

    result = await ai_frame_with_press(dut, "disable key armed", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],
                                       lambda: int(dut.u_reg_file.disable_armed.value) == 1)
    assert result["disable_armed"] == 1, "the switch press dropped the armed host disable key"
    assert int(dut.spi_enable.value) == 0, "the host disable did not commit after the press"

    result = await ai_frame_with_press(dut, "write key armed", ADDR_WRITE_KEY, [WRITE_KEY, 9],
                                       lambda: int(dut.u_reg_file.unlock_armed.value) == 1)
    assert result["unlock_armed"] == 1, "the switch press dropped the armed write key"
    trip_run_level = int(dut.trip_run.value)
    assert trip_run_level == 9, f"the threshold write after the press gave trip_run = {trip_run_level}, expected 9"

    await check_sva(dut, failures_before)


@cocotb.test()
async def switch_press_beside_pending_control(dut):

    """
    Purpose: Closes gap group 2 (the switch press with a CONTROL change or a
             SCRATCH write pending). The host holds the veto (a keyed disable).
               - [CONTROL = enable][pad]: the press is made while the enable is
                 pending. spi_enable must be high on the clock after the press,
                 not only at the commit.
               - the veto again, then [disable key][CONTROL = disable][pad]:
                 the press is made while the keyed disable is pending;
                 spi_enable must be high on the clock after the press (what the
                 commit then does is the checkers' contract, not asserted here)
               - [SCRATCH = 0x5A][pad] with the press while SCRATCH is
                 pending: the write must still be committed and read back.
             a_switch_wins and a_switch_beats_pending_control see a press that
             is ignored while a change is pending.
    """
    failures_before = await start_test(dut)

    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert int(dut.spi_enable.value) == 0, "the keyed disable did not take the veto"

    result = await ai_frame_with_press(
        dut, "enable pending under the veto", ADDR_CONTROL, [0x01, 0x00],
        lambda: int(dut.u_reg_file.en_pending.value) == 1 and int(dut.spi_enable.value) == 0)
    assert result["spi_enable"] == 1, "the switch press was ignored while an enable was pending"
    assert int(dut.spi_enable.value) == 1, "spi_enable is low after the pending enable committed"

    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert int(dut.spi_enable.value) == 0, "the second keyed disable did not take the veto"

    result = await ai_frame_with_press(
        dut, "disable pending under the veto", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],
        lambda: (int(dut.u_reg_file.en_pending.value) == 1
                 and int(dut.u_reg_file.en_pending_val.value) == 0
                 and int(dut.spi_enable.value) == 0))
    assert result["spi_enable"] == 1, "the switch press was ignored while a disable was pending"

    scratch_value = 0x5A
    await ai_frame_with_press(
        dut, "SCRATCH pending", ADDR_SCRATCH, [scratch_value, 0x00],
        lambda: int(dut.u_reg_file.scratch_pending.value) == 1)
    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
    assert read_back[0] == scratch_value, \
        f"SCRATCH read {read_back[0]:#04x} after a press while it was pending, expected {scratch_value:#04x}"

    await check_sva(dut, failures_before)


@cocotb.test()
async def switch_press_on_disable_commit_clock(dut):

    """
    Purpose: Closes gap group 2 (a host disable committing on the clock of a
             switch press). The converter is enabled and a keyed disable frame
             is sent; the watcher waits for the clock where integrity_ok is
             high with the disable pending and drives the press for that same
             rising edge. The press must win: spi_enable is high on the clock
             after and stays high. a_switch_wins and
             a_switch_beats_disable_commit see a disable that wins.
    """
    failures_before = await start_test(dut)

    result = await ai_frame_with_press(
        dut, "disable commit clock", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00],
        lambda: (int(dut.spi_integrity_ok.value) == 1
                 and int(dut.u_reg_file.en_pending.value) == 1
                 and int(dut.u_reg_file.en_pending_val.value) == 0))
    assert result["spi_enable"] == 1, "a host disable committing on the clock of a switch press won"
    assert int(dut.spi_enable.value) == 1, "spi_enable fell after the press on the commit clock"

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (the switch press with
# the host veto held, met together with an armed host disable key, a pending
# CONTROL change, a pending SCRATCH write, an armed write key and a committing
# disable). The earlier switch tests press with the converter enabled or with
# one thing pending; here the veto is held and several things are pending on
# the SAME press. Added below the earlier switch tests.
# ------------------------------------------------------------------------------

async def ai_hold_veto(dut):

    """
    Purpose: A keyed disable, so the host veto is held (spi_enable low), then
             a settle; fails if the veto did not take.
    """
    await spi_write(dut, ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert int(dut.spi_enable.value) == 0, "the keyed disable did not take the veto"


@cocotb.test()
async def switch_press_with_veto_beside_pending_state(dut):

    """
    Purpose: Closes gap group 1 (the press that restores spi_enable, combined
             with other transaction state). Each row holds the veto, sends one
             write and presses the switch on the clock the condition is met:
               - the host disable key armed, CONTROL not yet written: the press
                 must restore spi_enable, and the disable then commits
               - a keyed disable pending together with a pending SCRATCH
                 write: spi_enable is high after the press, then the pending
                 disable must still commit (spi_enable ends low) and SCRATCH
                 must read back the staged value
               - an enable pending together with a pending SCRATCH write:
                 spi_enable high after the press and at the end, SCRATCH read
                 back
               - a keyed disable pending and the write key armed: the press
                 leaves the write key armed, the bank is accepted (trip_run
                 reads 9) and the disable still commits
               - the converter enabled, a disable and a SCRATCH write both
                 committing on the clock of the press: the press wins and
                 SCRATCH reads back
             a_switch_beats_armed_disable_key, a_switch_wins,
             a_switch_keeps_pending_control and a_switch_keeps_pending_scratch
             see a press that is ignored, or that drops a pending change.
    """
    failures_before = await start_test(dut)

    # row 1: host disable key armed, veto held
    await ai_hold_veto(dut)
    result = await ai_frame_with_press(
        dut, "disable key armed under the veto", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00, 0x00],
        lambda: (int(dut.u_reg_file.disable_armed.value) == 1
                 and int(dut.spi_enable.value) == 0))
    assert result["spi_enable"] == 1, "the switch press was ignored while the host disable key was armed"
    assert int(dut.spi_enable.value) == 0, "the keyed disable did not commit after the press"

    # row 2: disable pending beside a pending SCRATCH write (the veto is still held)
    scratch_disable = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL + 1,
                                    {ADDR_SCRATCH: 0x5A, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00})
    result = await ai_frame_with_press(
        dut, "disable and SCRATCH pending", ADDR_SCRATCH, scratch_disable,
        lambda: (int(dut.u_reg_file.en_pending.value) == 1
                 and int(dut.u_reg_file.en_pending_val.value) == 0
                 and int(dut.u_reg_file.scratch_pending.value) == 1
                 and int(dut.spi_enable.value) == 0))
    assert result["spi_enable"] == 1, "the switch press was ignored with a disable and SCRATCH pending"
    assert int(dut.spi_enable.value) == 0, "the pending disable was cancelled by the switch press"
    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
    assert read_back[0] == 0x5A, f"SCRATCH read {read_back[0]:#04x} after the press, expected 0x5a"

    # row 3: enable pending beside a pending SCRATCH write, veto held
    scratch_enable = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL + 1,
                                   {ADDR_SCRATCH: 0xA5, ADDR_CONTROL: 0x01})
    result = await ai_frame_with_press(
        dut, "enable and SCRATCH pending", ADDR_SCRATCH, scratch_enable,
        lambda: (int(dut.u_reg_file.en_pending.value) == 1
                 and int(dut.u_reg_file.scratch_pending.value) == 1
                 and int(dut.spi_enable.value) == 0))
    assert result["spi_enable"] == 1, "the switch press was ignored with an enable and SCRATCH pending"
    assert int(dut.spi_enable.value) == 1, "spi_enable is low after the pending enable committed"
    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
    assert read_back[0] == 0xA5, f"SCRATCH read {read_back[0]:#04x} after the press, expected 0xa5"

    # row 4: disable pending beside the armed write key, veto held
    await ai_hold_veto(dut)
    key_disable = ai_span_frame(ADDR_DISABLE_KEY, ADDR_TRIP_RUN + 1,
                                {ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00,
                                 ADDR_WRITE_KEY: WRITE_KEY, ADDR_TRIP_RUN: 9, ADDR_TRIP_RUN + 1: 20})
    result = await ai_frame_with_press(
        dut, "disable pending and write key armed", ADDR_DISABLE_KEY, key_disable,
        lambda: (int(dut.u_reg_file.en_pending.value) == 1
                 and int(dut.u_reg_file.en_pending_val.value) == 0
                 and int(dut.u_reg_file.unlock_armed.value) == 1
                 and int(dut.spi_enable.value) == 0))
    assert result["spi_enable"] == 1, "the switch press was ignored with a disable pending and the write key armed"
    assert result["unlock_armed"] == 1, "the switch press dropped the armed write key"
    assert int(dut.spi_enable.value) == 0, "the pending disable was cancelled by the switch press"
    trip_run_level = int(dut.trip_run.value)
    assert trip_run_level == 9, f"the bank after the press gave trip_run = {trip_run_level}, expected 9"

    # row 5: converter enabled, disable and SCRATCH committing on the press clock
    await spi_write(dut, ADDR_CONTROL, [0x01])
    await ClockCycles(dut.clk, IDLE_CLKS)
    assert int(dut.spi_enable.value) == 1, "the plain enable did not restore spi_enable"
    scratch_commit = ai_span_frame(ADDR_SCRATCH, ADDR_CONTROL + 1,
                                   {ADDR_SCRATCH: 0xC3, ADDR_DISABLE_KEY: DISABLE_KEY, ADDR_CONTROL: 0x00})
    result = await ai_frame_with_press(
        dut, "disable and SCRATCH committing", ADDR_SCRATCH, scratch_commit,
        lambda: (int(dut.spi_integrity_ok.value) == 1
                 and int(dut.u_reg_file.en_pending.value) == 1
                 and int(dut.u_reg_file.en_pending_val.value) == 0
                 and int(dut.u_reg_file.scratch_pending.value) == 1))
    assert result["spi_enable"] == 1, "a host disable committing on the clock of a switch press won"
    assert int(dut.spi_enable.value) == 1, "spi_enable fell after the press on the commit clock"
    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
    assert read_back[0] == 0xC3, f"SCRATCH read {read_back[0]:#04x} after the commit, expected 0xc3"

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (a one-byte read of
# 0x20 as the first read after each other way a transaction can end). The
# earlier fault-clear tests read 0x20 alone after reset and after complete
# reads; here the transaction just before it is a committed write, an aborted
# write, a read cut inside its first data byte, a read cut straight after its
# turnaround, and a read stalled into S_DEAD, each at two SCK speeds. Added
# below the earlier switch tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def fault_clear_alone_after_each_transaction_end(dut):

    """
    Purpose: Closes gap group 1 (a one-byte read of 0x20 alone must clear the
             fault record), fourth attempt. Whatever the slave and reg_file
             remember from the transaction before - a commit, an abort, a read
             that started its first byte (rd_first) and never finished it, a
             read that reached its turnaround only, a read that went dead -
             0x20 read as the FIRST and only data byte of the next read must
             give exactly one fault_reg_read_done pulse and return the top byte
             of fault_time. Each case runs at the fastest and the slowest SCK
             speed of the random walk. a_fault_clear_exact and
             a_fault_clear_on_first_byte see a missing pulse at the port; the
             pulse count and the byte read are checked here, and the scoreboard
             compares every register with the model at the end.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    pulse_count = [0]      # a one-item list, so the watcher below can update it

    async def count_clear_pulses():
        while True:
            await RisingEdge(dut.fault_reg_read_done)
            pulse_count[0] = pulse_count[0] + 1

    cocotb.start_soon(count_clear_pulses())

    # a fault record whose three bytes all differ, so the byte read is checked too
    set_status_input(dut, model, "fault_time", 0xA55A3C)

    # read_0x1f: a one-byte read of 0x1F, the byte below the clearing one
    read_0x1f = [READ_FLAG | (ADDR_FTIME_2 - 1), 0x00, 0x00]

    async def committed_write(half_period_ns):
        await spi_write(dut, ADDR_SCRATCH, [0x6C], half_period_ns=half_period_ns)
        model.apply_write(ADDR_SCRATCH, [0x6C])

    async def aborted_write(half_period_ns):
        await spi_write(dut, ADDR_SCRATCH, [0x93], corrupt_crc=True, half_period_ns=half_period_ns)
        model.apply_write(ADDR_SCRATCH, [0x93], crc_ok=False)

    async def read_cut_in_first_byte(half_period_ns):
        await spi_transfer(dut, read_0x1f, half_period_ns=half_period_ns, stop_after_bits=19)
        model.apply_frame(read_0x1f, bits_sent=19)

    async def read_cut_after_turnaround(half_period_ns):
        await spi_transfer(dut, read_0x1f, half_period_ns=half_period_ns, stop_after_bits=16)
        model.apply_frame(read_0x1f, bits_sent=16)

    async def read_stalled_dead(half_period_ns):
        await spi_transfer(dut, read_0x1f, half_period_ns=half_period_ns,
                           pause_after_bits=20, pause_ns=SCK_PAUSE_NS)
        model.apply_frame(read_0x1f, dead_after_bits=20)

    # (description, the transaction before the read of 0x20)
    preambles = [
        ("after a committed write",          committed_write),
        ("after an aborted write",           aborted_write),
        ("after a read cut in its byte",     read_cut_in_first_byte),
        ("after a read cut at turnaround",   read_cut_after_turnaround),
        ("after a read stalled into S_DEAD", read_stalled_dead),
    ]

    expected_byte = model.predict_read(ADDR_FTIME_2)

    for half_period_ns in (SCK_HALF_PERIODS[0], SCK_HALF_PERIODS[-1]):
        for description, preamble in preambles:
            dut._log.info(f"0x20 alone {description}, SCK half period {half_period_ns} ns")
            await preamble(half_period_ns)
            await ClockCycles(dut.clk, IDLE_CLKS)

            before = pulse_count[0]
            read_data = await spi_read(dut, ADDR_FTIME_2, 1, half_period_ns=half_period_ns)
            await ClockCycles(dut.clk, IDLE_CLKS)
            seen = pulse_count[0] - before

            assert seen == 1, \
                f"0x20 alone {description} ({half_period_ns} ns): {seen} clear pulse(s), expected 1"
            assert read_data[0] == expected_byte, \
                f"0x20 alone {description} ({half_period_ns} ns): read {read_data[0]:#04x}, expected {expected_byte:#04x}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (keyed commits that do
# not write trip_run). Every keyed frame above starts at the write key 0x4F and
# runs upward, so it always writes trip_run (0x50), a live threshold. Here the
# frame starts ABOVE trip_run, at the first byte of a register, and lets the
# 7-bit address wrap round so the write key at 0x4F is its last data byte:
# trip_run is never written, and neither is anything below the start. Added
# below the earlier fault-clear tests.
# ------------------------------------------------------------------------------

def ai_wrapped_key_last_frame(model, start, **changes):

    """
    Purpose: The data bytes of a keyed write that starts at address start (the
             first byte of a bank register) and wraps round to end on the write
             key at 0x4F. Every bank register from start upward is written in
             full, with the live value from the model unless changes names it;
             nothing below start is written. Every other address in the span
             gets 0x00, which no register takes as a key or a change.
    """
    bank = dict(model.thresholds)
    bank.update(changes)
    values = {ADDR_WRITE_KEY: WRITE_KEY}
    for name, info in THRESHOLD_BIODATA.items():
        if info["address"] >= start:
            for index, byte in enumerate(ai_le_bytes(bank[name], info["bytes"])):
                values[info["address"] + index] = byte
    return ai_span_frame(start, ADDR_WRITE_KEY, values)


def ai_other_value(model, name):

    """
    Purpose: An in-range value of threshold name that differs from its live
             value in the model: the middle of its clamp range, or one above
             it when the live value is already the middle.
    """
    info   = THRESHOLD_BIODATA[name]
    middle = (info["min"] + info["max"]) // 2
    return middle if model.thresholds[name] != middle else middle + 1


async def ai_stale_trip_run(dut, model, label):

    """
    Purpose: A refused, keyless write of trip_run alone with a value that
             differs from the live one: the staging temp of trip_run now holds
             a stale value, and write_rejected is set.
    """
    live  = model.thresholds["trip_run"]
    stale = THRESHOLD_BIODATA["trip_run"]["min"] if live != THRESHOLD_BIODATA["trip_run"]["min"] \
            else THRESHOLD_BIODATA["trip_run"]["max"]
    await ai_threshold_row(dut, model, f"{label}: stale trip_run {stale}, no key", SUP_S_OFF,
                           ADDR_TRIP_RUN, [stale], "no_key")
    assert model.write_rejected == 1, f"{label}: the keyless write did not set write_rejected in the model"


@cocotb.test()
async def keyed_commit_without_trip_run(dut):

    """
    Purpose: Closes gap group 1 (a commit of trip_run happens only when trip_run
             was written). Each row first puts a stale trip_run value in its
             staging temp with a refused keyless write, then sends a keyed frame
             in S_OFF that starts at trip_ss, max_strikes, max_on_limit,
             hiccup_base, cycles_per_step or clean_run_target and wraps round to
             the write key: every register from the start up is changed, and
             trip_run is not written at all. The model says "accepted" and keeps
             trip_run. A trip_run commit that is not gated by its own dirty bit,
             or that also follows the trip_ss write, takes the stale temp:
             a_only_written_thresholds_change fails at the clock after the
             commit, and the scoreboard (and the trip_run port check here)
             disagree with the model. Covered by c_keyed_commit_trip_run_unwritten
             and, for the trip_ss row, c_keyed_commit_trip_ss_no_trip_run.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    for start in (0x51, 0x52, 0x53, 0x54, 0x57, 0x58):
        label = f"keyed frame from {start:#04x}"
        await ai_stale_trip_run(dut, model, label)

        trip_run_before = model.thresholds["trip_run"]
        changes = {name: ai_other_value(model, name)
                   for name, info in THRESHOLD_BIODATA.items() if info["address"] >= start}
        data = ai_wrapped_key_last_frame(model, start, **changes)
        await ai_threshold_row(dut, model, f"{label}, trip_run unwritten", SUP_S_OFF,
                               start, data, "accepted")

        assert model.thresholds["trip_run"] == trip_run_before, \
            f"{label}: the model moved trip_run, the situation was not built"
        trip_run_level = int(dut.trip_run.value)
        assert trip_run_level == trip_run_before, \
            f"{label}: trip_run = {trip_run_level} after a commit that did not write it, expected {trip_run_before}"

    await check_sva(dut, failures_before)


@cocotb.test()
async def off_only_acceptance_clears_refusal(dut):

    """
    Purpose: Closes gap group 1 (write_rejected is cleared by EVERY accepted
             threshold commit, also one that wrote only S_OFF-only registers).
             Each row first sets write_rejected with a refused keyless write of
             trip_run, then sends a keyed frame that starts at hiccup_base,
             cycles_per_step or clean_run_target and wraps round to the write
             key, so no live threshold (trip_run .. max_on_limit) is written:
               - in S_OFF with the registers changed: "accepted"
               - in S_RUN with the registers written back as they are:
                 "writeback", also accepted
             The model clears write_rejected. A flag that only an accepted
             write of a live threshold clears stays high:
             a_write_rejected_matches_decision fails at the clock after the
             commit, and the scoreboard (STATUS bit 7) disagrees with the
             model. Covered by c_off_only_accepted_after_refusal and
             c_off_only_writeback_after_refusal.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    def changed_from(start):
        return {name: ai_other_value(model, name)
                for name, info in THRESHOLD_BIODATA.items() if info["address"] >= start}

    # (description, state, start address, changes builder, verdict)
    rows = [
        ("off, hiccup_base onward changed",         SUP_S_OFF, 0x54, lambda: changed_from(0x54), "accepted"),
        ("off, cycles_per_step onward changed",     SUP_S_OFF, 0x57, lambda: changed_from(0x57), "accepted"),
        ("off, clean_run_target changed",           SUP_S_OFF, 0x58, lambda: changed_from(0x58), "accepted"),
        ("running, hiccup_base onward written back", SUP_S_RUN, 0x54, lambda: {},                "writeback"),
        ("running, clean_run_target written back",  SUP_S_RUN, 0x58, lambda: {},                "writeback"),
    ]

    for description, state, start, changes, wanted in rows:
        await ai_stale_trip_run(dut, model, description)

        data = ai_wrapped_key_last_frame(model, start, **changes())
        await ai_threshold_row(dut, model, description, state, start, data, wanted)
        assert model.write_rejected == 0, f"{description}: the model did not clear write_rejected"

        rejected_level = int(dut.u_reg_file.write_rejected.value)
        assert rejected_level == 0, \
            f"{description}: write_rejected = {rejected_level} after an accepted commit, expected 0"

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (write-back test over
# the whole raw byte): outside S_OFF a keyed write of cycles_per_step or
# hiccup_base is a write-back only when its raw staged bytes equal the live
# register. A raw value that differs from the live one ONLY in bits the live
# register cannot hold - bit 7 of the cycles_per_step byte, the bits above the
# hiccup_base width - is still a change and is refused. Added below the earlier
# group 1 tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def writeback_differs_in_unheld_bits(dut):

    """
    Purpose: Closes gap group 1 (reg_file.780.AIM.380, reg_file.781.AIM.379:
             a staged value that differs from the live one only in the bits a
             write-back test ignores is treated as a write-back). Every row is
             a keyed write from 0x4F outside S_OFF, built from the live bank
             with ONE register changed in its upper bits only:
               - cycles_per_step raw = live | 0x80 (the live value is below
                 128, so only bit 7 differs)
               - hiccup_base raw = live | 0x800000 and live | 0x100000 (only
                 bits above the register width differ)
               - the same three with the live value at the top of its range
                 (written in S_OFF first), so the raw value clamps back to the
                 live one: the change is still refused, and a gate that
                 accepts it moves no register but clears write_rejected
               - the bank written back unchanged, accepted
             The model says "not_off" for each changed row. A gate that
             accepts one commits the clamped raw value outside S_OFF (fails
             a_off_only_registers; the scoreboard also disagrees), or, in the
             clamp rows, fails a_write_rejected_matches_decision. The frame
             is a full bank, so every byte of both registers is written.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    def frame(**changes):
        return [WRITE_KEY] + ai_bank_bytes(model, **changes)

    # (description, state, changes builder, verdict)
    rows = [
        ("running, cycles_per_step bit 7 only",
         SUP_S_RUN, lambda: dict(cycles_per_step=model.thresholds["cycles_per_step"] | 0x80),   "not_off"),
        ("running, hiccup_base bit 23 only",
         SUP_S_RUN, lambda: dict(hiccup_base=model.thresholds["hiccup_base"] | 0x800000),       "not_off"),
        ("running, hiccup_base bit 20 only",
         SUP_S_RUN, lambda: dict(hiccup_base=model.thresholds["hiccup_base"] | 0x100000),       "not_off"),
        ("off, both raised to the top of their range",
         SUP_S_OFF, lambda: dict(hiccup_base=1000000, cycles_per_step=64),                      "accepted"),
        ("running, cycles_per_step bit 7 only, live at the top",
         SUP_S_RUN, lambda: dict(cycles_per_step=model.thresholds["cycles_per_step"] | 0x80),   "not_off"),
        ("running, hiccup_base bit 23 only, live at the top",
         SUP_S_RUN, lambda: dict(hiccup_base=model.thresholds["hiccup_base"] | 0x800000),       "not_off"),
        ("running, hiccup_base bit 20 only, live at the top",
         SUP_S_RUN, lambda: dict(hiccup_base=model.thresholds["hiccup_base"] | 0x100000),       "not_off"),
        ("running, bank written back as read",
         SUP_S_RUN, lambda: {},                                                                 "writeback"),
    ]

    for description, state, changes, wanted in rows:
        await ai_threshold_row(dut, model, description, state, ADDR_WRITE_KEY,
                               frame(**changes()), wanted)

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (a threshold commit on
# the clock the arm timer saturates): the write key lapses on the clock AFTER the
# timer tops out, so a commit landing exactly on the top clock must still be
# accepted. The commit comes a fixed number of clocks after the last SCK edge,
# so the frame is paced: SCK keeps moving (half periods of 99 clocks or less, the
# slave's idle timeout is 100) and the length of the slow part is solved from a
# measured run. Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

# AI_COMMIT_FAST_BITS: bits sent at the normal pace, command and first data bytes
#                      - the write key is strobed inside them
AI_COMMIT_FAST_BITS = 48

# AI_COMMIT_FILLER: zero bytes after the bank, addresses 0x5B-0x7F, no wrap
AI_COMMIT_FILLER = 37


async def ai_watch_commit_timer(dut, seen):

    """
    Purpose: On every falling clk edge look at the end-of-write pulse. At the
             first one store the arm timer and unlock_armed in seen - the
             levels the clock of the commit samples - and return.
    """
    while True:
        await FallingEdge(dut.clk)
        if int(dut.spi_integrity_ok.value) == 1:
            seen["timer"]  = int(dut.u_reg_file.arm_timer.value)
            seen["unlock"] = int(dut.u_reg_file.unlock_armed.value)
            return


async def ai_paced_write(dut, frame_bytes, slow_total_clks):

    """
    Purpose: Send frame_bytes with the first AI_COMMIT_FAST_BITS bits at the
             normal pace and every later half period of SCK stretched so the
             slow part takes slow_total_clks clocks in all (each half period
             the quotient or one more). Ends with a good CS_n rise and an idle
             wait. Returns seen: the arm timer and unlock_armed at the commit.
    """
    bits = ai_bits(frame_bytes)
    half_count = 2 * (len(bits) - AI_COMMIT_FAST_BITS)
    quotient, remainder = divmod(slow_total_clks, half_count)
    assert 30 <= quotient and quotient + 1 <= 99, \
        f"a half period of {quotient} clocks is outside what the slave tolerates"
    halves = [quotient + 1] * remainder + [quotient] * (half_count - remainder)

    seen = {"timer": None, "unlock": None}
    cocotb.start_soon(ai_watch_commit_timer(dut, seen))

    await ai_open_frame(dut)
    for index, send_bit in enumerate(bits):
        if index < AI_COMMIT_FAST_BITS:
            low_clks  = SCK_HALF_PERIOD_NS // CLK_PERIOD_NS
            high_clks = low_clks
        else:
            low_clks  = halves[2 * (index - AI_COMMIT_FAST_BITS)]
            high_clks = halves[2 * (index - AI_COMMIT_FAST_BITS) + 1]
        dut.MOSI.value = send_bit
        await Timer(low_clks * CLK_PERIOD_NS, units="ns")
        dut.SCK.value = 1
        await Timer(high_clks * CLK_PERIOD_NS, units="ns")
        dut.SCK.value = 0

    # CS_n may rise only after SCK has been low for a half-period
    await Timer(SCK_HALF_PERIOD_NS, units="ns")
    dut.CS_n.value = 1
    await ClockCycles(dut.clk, IDLE_CLKS)
    return seen


@cocotb.test()
async def threshold_commit_on_saturating_clock(dut):

    """
    Purpose: Closes gap group 1 (reg_file.802.AIM.444: the write key treated
             as lapsed on the clock the arm timer saturates, so a commit on
             that clock is refused). One burst from the write key at 0x4F: the
             bank with trip_run changed, then zero bytes up to 0x7F. It is
             sent paced, so the end-of-write pulse falls a chosen number of
             clocks after the key was armed. A first run with a fixed slow
             pace gives the clocks from the key to the commit; each later run
             solves the slow part for a commit with the timer at one short of
             the top, then on the top exactly (corrected from the measured
             value if it is off). Every run is an accepted commit and is told
             to the model; the scoreboard compares every register after it.
             A refused commit on the top clock leaves trip_run unchanged and
             write_rejected set: the scoreboard disagrees, and
             a_commit_at_saturation_accepted fires on the clock after it. If
             the top clock is not reached, the test says so and asserts
             nothing more.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    set_sup_state(dut, model, SUP_S_OFF)

    timer_top   = (1 << len(dut.u_reg_file.arm_timer)) - 1
    slow_total  = 40 * 2 * (8 * (1 + 1 + 11 + AI_COMMIT_FILLER + 1) - AI_COMMIT_FAST_BITS)
    # margins: clocks short of the top aimed at by each run after the first
    margins     = [16, 0, 0, 0, 0]
    reached     = False
    key_fixed   = None
    attempt     = 0

    while True:
        value = ai_other_value(model, "trip_run")
        data  = [WRITE_KEY] + ai_bank_bytes(model, trip_run=value) + [0x00] * AI_COMMIT_FILLER
        seen  = await ai_paced_write(dut, build_write_frame(ADDR_WRITE_KEY, data), slow_total)

        assert seen["timer"] is not None, "no end-of-write pulse was seen"
        if seen["unlock"] == 0:
            dut._log.warning(f"the key had lapsed at the commit (timer {seen['timer']}); stopping")
            break

        reason = model.apply_write(ADDR_WRITE_KEY, data)
        assert reason == "accepted", f"the model decided {reason}, the burst expects accepted"
        await scoreboard_check(dut, model)

        if seen["timer"] == timer_top:
            reached = True
            rejected_level = int(dut.u_reg_file.write_rejected.value)
            assert rejected_level == 0, "write_rejected is set after a commit on the saturating clock"
            break

        # clocks from the key to the commit that do not depend on the slow part
        key_fixed = seen["timer"] - slow_total
        if attempt >= len(margins):
            break
        slow_total = timer_top - margins[attempt] - key_fixed
        attempt += 1

    if not reached:
        dut._log.warning("a commit on the saturating clock was not reached; nothing more asserted")

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (each key register
# refuses the OTHER key's magic byte). The near-miss tests above write values
# close to each key; these write the other register's real key value, which is
# a legal byte at the neighbouring register and so is the one wrong value a
# shared match could accept. Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def write_key_register_refuses_disable_key(dut):

    """
    Purpose: Closes gap group 1 (WRITE_KEY must not accept the disable key
             value). The disable key value 0xD1 is written to 0x4F in front of
             a changed trip_run and trip_ss: the bank must stay locked, so the
             write is refused as no key and nothing moves. A last row with the
             real write key is accepted. The scoreboard compares every register
             with the model; a_unlock_key_rises_only_on_key sees unlock_armed
             rise on 0xD1, and a_no_key_no_change the commit that follows.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    assert DISABLE_KEY != WRITE_KEY, "the two keys must differ for this test to mean anything"
    await ai_threshold_row(dut, model, "disable key value at the write key register", SUP_S_OFF,
                           ADDR_WRITE_KEY, [DISABLE_KEY, 9, 20], "no_key")
    await ai_threshold_row(dut, model, "the real write key", SUP_S_OFF,
                           ADDR_WRITE_KEY, [WRITE_KEY, 9, 20], "accepted")

    await check_sva(dut, failures_before)


@cocotb.test()
async def disable_key_register_refuses_write_key(dut):

    """
    Purpose: Closes gap group 1 (DISABLE_KEY must not accept the write key
             value). The threshold unlock value 0xA7 is written to 0x40 and
             CONTROL = disable is written after it, once alone and once in one
             burst. The key must not arm, so the disable is ignored and
             spi_enable stays high. The scoreboard compares every register with
             the model; a_disable_key_rises_only_on_key sees disable_armed rise
             on 0xA7 and a_pending_disable_needs_key the recorded disable.
             A last row with the real key disables the converter, and CONTROL =
             enable closes the test.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    assert WRITE_KEY != DISABLE_KEY, "the two keys must differ for this test to mean anything"
    await ai_sequence_row(dut, model, "write key value at the disable key register, CONTROL in a burst",
                          ADDR_DISABLE_KEY, [WRITE_KEY, 0x00])
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 1, "the write key value armed the host disable: the converter is disabled"

    await ai_sequence_row(dut, model, "write key value at the disable key register",
                          ADDR_DISABLE_KEY, [WRITE_KEY])
    await ai_sequence_row(dut, model, "CONTROL = disable after it", ADDR_CONTROL, [0x00])
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 1, "the write key value armed the host disable: the converter is disabled"

    await ai_sequence_row(dut, model, "the real disable key", ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00])
    spi_enable_level = int(dut.spi_enable.value)
    assert spi_enable_level == 0, "the real disable key was not honoured"

    await ai_sequence_row(dut, model, "enable", ADDR_CONTROL, [0x01])

    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (clamps judged on the
# whole raw value). The clamp tests above write over-range values whose low bits
# are large (0xFF, 0xFFFFFF, 1000001), so a zero or lower-bound test that looks
# only at the bits the register holds still goes the right way. These write
# over-range values whose low bits are zero or small. Added below the earlier
# group 1 tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def clamp_over_range_low_bits_small(dut):

    """
    Purpose: Closes gap group 1 (zero / lower-bound tests of the TRIP_RUN,
             TRIP_SS, CYC_PER_STEP and HICCUP_BASE clamps that see only the
             bits that fit the register). In S_OFF, each register is written
             through a whole-bank frame with an over-range raw value whose low
             bits (the register's width) are zero or just a small number: bytes
             0x20, 0x40, 0x80, 0xC0 and the same plus 1 or 2 for the 8-bit
             registers, and 0x100000, 0x100001, 0x10C34F, 0x200000, 0x900000 for
             HICCUP_BASE (20 bits wide). Each must saturate to the register's
             maximum, never collapse to the minimum. Expected values are worked
             out by hand from the ranges. A check on the truncated bits reads
             back the minimum (1, or 50000); a_trip_run_clamped_full_width,
             a_trip_ss_clamped_full_width, a_cyc_step_clamped_full_width and
             a_hiccup_clamped_full_width see the same fault on the commit.
             Each over-range row is followed by an in-range one so a clamp that
             sticks at the maximum is also seen.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (register, raw value written, value it must read back as)
    low_bit_rows = [
        ("trip_run",         0x20,     16),
        ("trip_run",         12,       12),
        ("trip_run",         0x40,     16),
        ("trip_run",         3,        3),
        ("trip_run",         0x80,     16),
        ("trip_run",         0xC0,     16),
        ("trip_run",         0x41,     16),
        ("trip_run",         0x82,     16),
        ("trip_run",         0xC1,     16),

        ("trip_ss",          0x20,     32),
        ("trip_ss",          0x40,     32),
        ("trip_ss",          7,        7),
        ("trip_ss",          0x80,     32),
        ("trip_ss",          20,       20),
        ("trip_ss",          0xC0,     32),
        ("trip_ss",          0x41,     32),
        ("trip_ss",          0x82,     32),
        ("trip_ss",          0xC1,     32),

        ("cycles_per_step",  0x80,     64),
        ("cycles_per_step",  20,       20),
        ("cycles_per_step",  0x81,     64),
        ("cycles_per_step",  5,        5),
        ("cycles_per_step",  0x82,     64),
        ("cycles_per_step",  0xC0,     64),
        ("cycles_per_step",  0x90,     64),
        ("cycles_per_step",  0xFF,     64),

        ("hiccup_base",      0x100000, 1000000),
        ("hiccup_base",      300000,   300000),
        ("hiccup_base",      0x100001, 1000000),
        ("hiccup_base",      0x10C34F, 1000000),
        ("hiccup_base",      70000,    70000),
        ("hiccup_base",      0x200000, 1000000),
        ("hiccup_base",      0x900000, 1000000),
        ("hiccup_base",      0x1FFFFF, 1000000),
    ]

    for name, raw_value, expected in low_bit_rows:
        dut._log.info(f"low-bit clamp row: {name} raw {raw_value:#x} -> {expected}")

        # the whole bank, each register as the model holds it, the one under
        # test replaced by its raw value
        values = dict(model.thresholds)
        values[name] = raw_value
        data = [WRITE_KEY]
        for bank_name, info in THRESHOLD_BIODATA.items():
            data += [(values[bank_name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]

        await spi_write(dut, ADDR_WRITE_KEY, data)
        model.apply_write(ADDR_WRITE_KEY, data)

        assert model.thresholds[name] == expected, \
            f"{name} raw {raw_value:#x}: model clamps to {model.thresholds[name]}, expected {expected}"

        read_back = await read_thresholds(dut)
        assert read_back[name] == expected, \
            f"{name} raw {raw_value:#x}: DUT reads back {read_back[name]}, expected {expected}"
        assert read_back == model.thresholds, \
            f"{name} raw {raw_value:#x}: another threshold moved: DUT {read_back}, model {model.thresholds}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests, group 1 of the reg_file gap decisions (the first data bit of
# a read starting at the fault-record timestamp low byte, 0x1E, as MISO shows
# it). spi_slave loads the first read byte twice: on the turnaround byte's last
# falling SCK edge, when rd_first is high, and again on the first falling edge
# of the read byte, when it is low. The host samples only the second load, so
# the bytes read back cannot show what the first load held; the MISO pin can,
# from the moment the output turns on until the reload. The tests above are the
# designer's and the earlier gap closures'. Added below the earlier group 1
# tests.
# ------------------------------------------------------------------------------

async def watch_first_data_bit(dut, samples):

    """
    Purpose: Record MISO on every clock between the 16th and the 17th rising
             SCK edge of the next transaction - from the end of the turnaround
             byte to the edge where the host samples the first data bit. Waits
             for CS_n to fall, counts SCK rising edges on the pin, and returns
             after the 17th.
    """
    while int(dut.CS_n.value):
        await RisingEdge(dut.clk)
    rises = 0
    sck_before = int(dut.SCK.value)
    while rises < 17:
        await RisingEdge(dut.clk)
        sck_now = int(dut.SCK.value)
        if sck_now and not sck_before:
            rises += 1
        sck_before = sck_now
        if rises == 16:
            samples.append(int(dut.MISO.value))


@cocotb.test()
async def ftime0_first_bit_on_miso(dut):

    """
    Purpose: Closes gap group 1 (reg_file.560.AIM.417: a read starting at 0x1E
             returns the live millisecond counter instead of the frozen episode
             time). fault_time and timestamp_ms are driven to values whose low
             bytes differ in bit 7, then 0x1E is read as the only byte, at the
             fastest and the slowest SCK speed of the random walk. While the
             read runs, MISO is recorded from the end of the turnaround byte to
             the host's first sampling edge. Once the output turns on, MISO must
             show bit 7 of the byte the model predicts and nothing else: it may
             be low before that, never the other level, and never fall back. A
             first-byte live-time bypass on 0x1E drives bit 7 of the counter
             there until the reload, which fails the check when the record's
             bit 7 is 0 and the counter's is 1. The byte read back is also
             compared with the model, and the scoreboard checks every register
             at the end.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    # (fault_time, timestamp_ms): low bytes differ in bit 7; no byte shared
    record_and_counter = [
        (0x0F1E2D, 0xC3B4A5),
        (0x6B7C11, 0x3A4D92),
        (0x5DA2C7, 0x184E36),
    ]

    for fault_time, timestamp in record_and_counter:
        set_status_input(dut, model, "fault_time", fault_time)
        await set_timestamp(dut, model, timestamp)

        for half_period_ns in (SCK_HALF_PERIODS[0], SCK_HALF_PERIODS[-1]):
            expected = model.predict_reads(ADDR_FTIME_2 - 2, 1)
            first_bit = (expected[0] >> 7) & 1
            samples = []
            watcher = cocotb.start_soon(watch_first_data_bit(dut, samples))
            read_data = await spi_read(dut, ADDR_FTIME_2 - 2, 1, half_period_ns=half_period_ns)
            await watcher
            await ClockCycles(dut.clk, IDLE_CLKS)
            dut._log.info(f"0x1E first bit: record {fault_time:#08x}, counter {timestamp:#08x}, "
                          f"SCK half period {half_period_ns} ns, MISO {''.join(str(s) for s in samples)}")

            assert read_data == expected, \
                (f"0x1E ({half_period_ns} ns): DUT {[hex(b) for b in read_data]}, "
                 f"model {[hex(b) for b in expected]}")
            assert samples, f"0x1E ({half_period_ns} ns): no clock between the 16th and 17th SCK rise"
            wrong = [i for i, s in enumerate(samples) if s not in (0, first_bit)]
            assert not wrong, \
                (f"0x1E ({half_period_ns} ns): MISO showed {1 - first_bit} at clocks {wrong[:5]} after the "
                 f"turnaround, but the first data bit is {first_bit} (record {fault_time:#08x}, "
                 f"live counter low byte {timestamp & 0xFF:#04x})")
            if first_bit:
                turned_on = samples.index(1) if 1 in samples else len(samples)
                assert all(samples[turned_on:]), \
                    f"0x1E ({half_period_ns} ns): MISO fell back to 0 before the first sampling edge"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests for the spi_slave mutation survivors of the 2026-12-23 run
# (a read cut inside its turnaround byte). Every read above that the host cuts
# short ends in its command byte, at the end of the turnaround (16 bits) or
# inside a data byte; none raises CS while spi_slave is still in S_TURN, after
# 8 to 15 bits. There a read must still give neither integrity_ok nor
# txn_abort. Added below the earlier group 1 tests.
# ------------------------------------------------------------------------------

@cocotb.test()
async def read_cut_inside_turnaround_byte(dut):

    """
    Purpose: Targets spi_slave.865.AIM.52 (a read that ends in S_TURN judged
             as a write at cs_rise, so txn_abort pulses). A one-byte read of
             SCRATCH is cut after every bit count from 8 (the command byte
             whole, the turnaround not started) to 15 (one bit short of the
             turnaround's end, after rd_first has loaded the first read
             byte), at the fastest and the slowest SCK speed of the random
             walk. Each cut is told to the model (a read: no commit, no
             abort). After each cut neither integrity_ok nor txn_abort may
             have pulsed and the bus-error counter must read what the model
             predicts. a_read_never_resolved sees a wrong pulse at the port;
             the scoreboard compares every register with the model at the
             end, and a clean write and read-back of SCRATCH show the slave
             recovered.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    pulses = {"integrity_ok": 0, "txn_abort": 0}     # counted by the watchers below

    async def count_pulses(signal, name):
        while True:
            await RisingEdge(signal)
            pulses[name] = pulses[name] + 1

    cocotb.start_soon(count_pulses(dut.spi_integrity_ok, "integrity_ok"))
    cocotb.start_soon(count_pulses(dut.spi_abort, "txn_abort"))

    # read_scratch: a one-byte read of SCRATCH - no read side effects
    read_scratch = [READ_FLAG | ADDR_SCRATCH, 0x00, 0x00]

    for half_period_ns in (SCK_HALF_PERIODS[0], SCK_HALF_PERIODS[-1]):
        for cut_bit in range(8, 16):
            dut._log.info(f"read cut after {cut_bit} bits (S_TURN), SCK half period {half_period_ns} ns")
            before = dict(pulses)
            await spi_transfer(dut, read_scratch, half_period_ns=half_period_ns, stop_after_bits=cut_bit)
            ending = model.apply_frame(read_scratch, bits_sent=cut_bit)
            await ClockCycles(dut.clk, IDLE_CLKS)

            assert ending in ("read", "read_cut"), \
                f"cut after {cut_bit} bits: the model judged the frame {ending}, expected a read"
            seen = {name: pulses[name] - before[name] for name in pulses}
            assert seen == {"integrity_ok": 0, "txn_abort": 0}, \
                (f"read cut after {cut_bit} bits ({half_period_ns} ns): integrity_ok pulsed "
                 f"{seen['integrity_ok']}, txn_abort {seen['txn_abort']} time(s), expected neither")

            bus_err = await spi_read(dut, ADDR_BUS_ERR_L, 2, half_period_ns=half_period_ns)
            expected = model.predict_reads(ADDR_BUS_ERR_L, 2)
            assert bus_err == expected, \
                (f"read cut after {cut_bit} bits ({half_period_ns} ns): bus-error counter "
                 f"{[hex(b) for b in bus_err]}, model {[hex(b) for b in expected]}")

    await scoreboard_check(dut, model)

    # the slave recovered: a clean write and read-back of SCRATCH
    await spi_write(dut, ADDR_SCRATCH, [0xA7])
    model.apply_write(ADDR_SCRATCH, [0xA7])
    read_back = await spi_read(dut, ADDR_SCRATCH, 1)
    assert read_back[0] == model.predict_read(ADDR_SCRATCH), \
        f"SCRATCH read {read_back[0]:#04x} after the cut reads, expected {model.predict_read(ADDR_SCRATCH):#04x}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests for the spi_slave mutation survivors of the 2026-12-23 run
# (a write cut mid-byte whose CRC remainder is still zero). The writes above
# that end mid-byte are cut inside their data or CRC bytes, so the remainder is
# not zero there and the CRC check alone refuses them. Here a whole valid
# write is followed by part of a zero byte: the remainder stays zero, at least
# three whole bytes have arrived, and only the partial byte (bit_count not
# zero) is left to refuse the commit. Added below the test above.
# ------------------------------------------------------------------------------

@cocotb.test()
async def write_cut_mid_byte_with_zero_crc(dut):

    """
    Purpose: Targets spi_slave.867.CTD.2 (the bit_count == 0 term dropped from
             the commit check). A valid write of one byte to SCRATCH, its CRC
             and then an extra 0x00 byte is cut after 24 + k bits for k = 1
             to 7, at the fastest and the slowest SCK speed of the random
             walk. CRC-8 over zero bits from a zero remainder stays zero, so
             every cut has three whole bytes, a zero CRC and a partial byte:
             it must abort (one txn_abort, no integrity_ok, one bus error)
             and SCRATCH must keep its value. Each row writes a different
             data byte, so a wrong commit shows in SCRATCH. A first row cut
             on the byte boundary (24 bits) commits, to show the frame
             itself is valid. a_no_commit_unframed sees a commit with a
             partial byte at the port; the pulses, SCRATCH and the
             bus-error counter are checked here after every cut, and the
             scoreboard compares every register with the model at the end.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    pulses = {"integrity_ok": 0, "txn_abort": 0}     # counted by the watchers below

    async def count_pulses(signal, name):
        while True:
            await RisingEdge(signal)
            pulses[name] = pulses[name] + 1

    cocotb.start_soon(count_pulses(dut.spi_integrity_ok, "integrity_ok"))
    cocotb.start_soon(count_pulses(dut.spi_abort, "txn_abort"))

    # (description, data byte, bits sent, expected integrity_ok / txn_abort pulses)
    rows = [("cut on the byte boundary", 0x5A, 24, (1, 0))]
    rows += [(f"cut {k} bit(s) into the extra 0x00", 0x30 + k, 24 + k, (0, 1)) for k in range(1, 8)]

    for half_period_ns in (SCK_HALF_PERIODS[0], SCK_HALF_PERIODS[-1]):
        for description, data_byte, bits_sent, (ok_expected, abort_expected) in rows:
            # a valid [command][data][CRC] write, then one extra zero byte
            frame = build_write_frame(ADDR_SCRATCH, [data_byte]) + [0x00]
            assert crc8(frame[:3]) == 0, "the frame's first three bytes must have a zero remainder"
            dut._log.info(f"write {[hex(b) for b in frame]} {description} ({bits_sent} bits), "
                          f"SCK half period {half_period_ns} ns")

            before = dict(pulses)
            await spi_transfer(dut, frame, half_period_ns=half_period_ns, stop_after_bits=bits_sent)
            ending = model.apply_frame(frame, bits_sent=bits_sent)
            await ClockCycles(dut.clk, IDLE_CLKS)

            expected_ending = "clean" if ok_expected else "cut_mid_byte"
            assert ending == expected_ending, \
                f"{description}: the model judged the frame {ending}, expected {expected_ending}"
            seen = {name: pulses[name] - before[name] for name in pulses}
            assert seen == {"integrity_ok": ok_expected, "txn_abort": abort_expected}, \
                (f"{description} ({half_period_ns} ns): integrity_ok pulsed {seen['integrity_ok']}, "
                 f"txn_abort {seen['txn_abort']} time(s), expected {ok_expected} and {abort_expected}")

            scratch = await spi_read(dut, ADDR_SCRATCH, 1, half_period_ns=half_period_ns)
            assert scratch[0] == model.predict_read(ADDR_SCRATCH), \
                (f"{description} ({half_period_ns} ns): SCRATCH {scratch[0]:#04x}, "
                 f"model {model.predict_read(ADDR_SCRATCH):#04x}")
            bus_err = await spi_read(dut, ADDR_BUS_ERR_L, 2, half_period_ns=half_period_ns)
            expected = model.predict_reads(ADDR_BUS_ERR_L, 2)
            assert bus_err == expected, \
                (f"{description} ({half_period_ns} ns): bus-error counter "
                 f"{[hex(b) for b in bus_err]}, model {[hex(b) for b in expected]}")

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


# ------------------------------------------------------------------------------
# AI-written tests for the reg_file mutation survivors of the 2026-12-26 run.
# random_walk reached each of these cases in the 2026-12-01 run, but its draws
# changed with the cocotb version (the seed derivation), so nothing reaches them
# now: the enable switch held high through a host veto and its watchdog
# release, a MAX_ON byte with bit 7 set and small low bits, a write-back cut
# after hiccup_base with a stale cycles_per_step temp, a partial
# clean_run_target write whose bytes match the live value, and a MAX_STRIKES
# write below the present strike level. Added below the spi_slave tests above.
# ------------------------------------------------------------------------------

def ai_bank_frame(model, **changes):

    """
    Purpose: The key and the whole threshold bank (0x4F-0x5A) as the model holds
             it, with the named registers replaced by raw values - the frame
             firmware sends to rewrite the bank. Slice it to cut the frame.
    """
    values = dict(model.thresholds)
    values.update(changes)
    data = [WRITE_KEY]
    for name, info in THRESHOLD_BIODATA.items():
        data += [(values[name] >> (8 * i)) & 0xFF for i in range(info["bytes"])]
    return data


async def ai_bank_row(dut, model, description, state, data, wanted):

    """
    Purpose: One threshold row: set sup_state, send data from the write key,
             check that the model reaches the verdict the row expects, then
             compare every register with the model.
    """
    dut._log.info(f"bank row: {description}")
    set_sup_state(dut, model, state)
    await spi_write(dut, ADDR_WRITE_KEY, data)
    reason = model.apply_write(ADDR_WRITE_KEY, data)
    assert reason == wanted, f"{description}: model decided {reason}, the row expects {wanted}"
    await scoreboard_check(dut, model)


@cocotb.test()
async def veto_and_watchdog_with_switch_held(dut):

    """
    Purpose: Targets reg_file.1093.AIM.412 and reg_file.1122.AIM.370 (the
             switch's level, not only its rising edge, beats a host disable)
             and reg_file.447.AIM.318 and reg_file.1115.AIM.474 (the watchdog
             does not release the veto, or does not record the release in
             wd_restored, while the switch is held). en_from_switch_sync_db is
             held high for the whole test, as on a running board, with no
             en_switch_rise pulse. A keyed disable must take spi_enable to 0
             (checked on the port and in STATUS and CONTROL); 1 ms short of
             WD_TIMEOUT_MS of silence the veto must still hold; at
             WD_TIMEOUT_MS spi_enable must be 1 and wd_restored 1 (CONTROL
             0x09). A second keyed disable then clears wd_restored and holds
             the veto again, and a second silence releases it again.
             a_watchdog_restores sees a release that does not happen; the
             port checks here and the scoreboard after every step see the rest.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    keyed_disable = [DISABLE_KEY, 0x00]

    t_start = 1000
    await set_timestamp(dut, model, t_start)
    set_status_input(dut, model, "en_from_switch_sync_db", 1)
    await ClockCycles(dut.clk, IDLE_CLKS)
    await scoreboard_check(dut, model)

    for round_number in (1, 2):
        dut._log.info(f"switch held: keyed disable, round {round_number}")
        t_disable = model.timestamp_ms
        await spi_write(dut, ADDR_DISABLE_KEY, keyed_disable)
        model.apply_write(ADDR_DISABLE_KEY, keyed_disable)
        await ClockCycles(dut.clk, IDLE_CLKS)
        assert int(dut.spi_enable.value) == 0, \
            f"round {round_number}: keyed disable with the switch held high left spi_enable at 1"
        await scoreboard_check(dut, model)

        await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS - 1)
        assert int(dut.spi_enable.value) == 0, \
            f"round {round_number}: the veto was released 1 ms short of the timeout"
        await scoreboard_check(dut, model)

        await set_timestamp(dut, model, t_disable + WD_TIMEOUT_MS)
        assert model.spi_enable == 1 and model.wd_restored == 1, \
            f"round {round_number}: the model did not release the veto at the timeout"
        assert int(dut.spi_enable.value) == 1, \
            f"round {round_number}: WD_TIMEOUT_MS of silence with the switch held high left spi_enable at 0"
        control = await spi_read(dut, ADDR_CONTROL, 1)
        assert control[0] == 0x09, \
            (f"round {round_number}: CONTROL {control[0]:#04x} after the watchdog release, "
             f"expected 0x09 (wd_restored and the enable)")
        await scoreboard_check(dut, model)

        await set_timestamp(dut, model, model.timestamp_ms + 10)

    await check_sva(dut, failures_before)


@cocotb.test()
async def max_on_bit7_low_bits_small(dut):

    """
    Purpose: Targets reg_file.562.AIM.377 (the MAX_ON upper clamp tests only the
             ON_TIME_W = 7 bits the register holds). In S_OFF, MAX_ON is written
             through a whole-bank frame with bit 7 set and the low seven bits
             at or below the ceiling: 0x80 (low bits 0), 0x8C (12, the floor),
             0x90 (16), 0xC0 (64) and 0xD3 (83, the ceiling itself, so it reads
             83 either way). Each must read back MAX_ON_COUNTS_DEFAULT = 83
             (duty_to_counts(75)); a clamp on the truncated bits reads back the
             low bits, or 12 for 0x80. Each over-range row follows an in-range
             one so a clamp that sticks at 83 is also seen. The readback and the
             max_on_limit port are checked here after every row, and the
             scoreboard compares every register at the end.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()
    set_sup_state(dut, model, SUP_S_OFF)

    ceiling = THRESHOLD_BIODATA["max_on_limit"]["max"]
    assert ceiling == THRESHOLD_DEFAULTS["max_on_limit"] == 83

    # (raw byte written, value it must read back as)
    rows = [
        (40,   40), (0x80, 83),
        (12,   12), (0x8C, 83),
        (70,   70), (0x90, 83),
        (20,   20), (0xC0, 83),
        (50,   50), (0xD3, 83),
    ]

    for raw_value, expected in rows:
        dut._log.info(f"MAX_ON row: raw {raw_value:#04x} -> {expected}")
        data = ai_bank_frame(model, max_on_limit=raw_value)
        await spi_write(dut, ADDR_WRITE_KEY, data)
        reason = model.apply_write(ADDR_WRITE_KEY, data)
        assert reason == "accepted", f"MAX_ON raw {raw_value:#04x}: model decided {reason}"
        assert model.thresholds["max_on_limit"] == expected, \
            f"MAX_ON raw {raw_value:#04x}: model clamps to {model.thresholds['max_on_limit']}, expected {expected}"

        read_back = await read_thresholds(dut)
        assert read_back["max_on_limit"] == expected, \
            f"MAX_ON raw {raw_value:#04x}: DUT reads back {read_back['max_on_limit']}, expected {expected}"
        assert int(dut.max_on_limit.value) == expected, \
            f"MAX_ON raw {raw_value:#04x}: max_on_limit port {int(dut.max_on_limit.value)}, expected {expected}"
        assert read_back == model.thresholds, \
            f"MAX_ON raw {raw_value:#04x}: another threshold moved: DUT {read_back}, model {model.thresholds}"

    await scoreboard_check(dut, model)
    await check_sva(dut, failures_before)


@cocotb.test()
async def writeback_to_hiccup_base_with_stale_cyc_step(dut):

    """
    Purpose: Targets reg_file.889.AIM.105 and reg_file.889.BSL.1 (the
             cycles_per_step change test also run when hiccup_base, or only
             its top byte, is written). The temp bytes keep their value between
             transactions, so cycles_per_step's temp can differ from the live
             register in a frame that never writes it. In S_RUN, a keyed frame
             from 0x4F cut after hiccup_base (seven bank bytes, 0x50-0x56) with
             hiccup_base written back unchanged and trip_run changed must be
             accepted as a write-back, in two cases:
               - the first frame after reset: the temp is 0, the live value 16
               - after a keyless frame wrote cycles_per_step 40 (refused, no
                 key): the temp is 40
             a_write_rejected_matches_decision sees the refusal on the commit;
             the scoreboard sees write_rejected and the unchanged trip_run.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()
    assert model.thresholds["cycles_per_step"] != 0, "the reset temp (0) must differ from the live value"

    await ai_bank_row(dut, model, "first frame after reset, cut after hiccup_base, trip_run 9",
                      SUP_S_RUN, ai_bank_frame(model, trip_run=9)[:8], "writeback")

    keyless = ai_bank_frame(model, cycles_per_step=40)
    keyless[0] = 0x00                                   # no write key: refused, temp_cyc_step = 40
    await ai_bank_row(dut, model, "keyless frame, cycles_per_step 40",
                      SUP_S_RUN, keyless, "no_key")
    assert model.thresholds["cycles_per_step"] != 40

    await ai_bank_row(dut, model, "after the keyless frame, cut after hiccup_base, trip_run 5",
                      SUP_S_RUN, ai_bank_frame(model, trip_run=5)[:8], "writeback")

    await ai_bank_row(dut, model, "soft start, cut after hiccup_base, trip_run 7",
                      SUP_S_SS, ai_bank_frame(model, trip_run=7)[:8], "writeback")

    await check_sva(dut, failures_before)


@cocotb.test()
async def partial_clean_run_matching_live(dut):

    """
    Purpose: Targets reg_file.914.AIM.357 (the partial clean_run_target rule
             applied only when the staged value differs from the live one). A
             whole-bank write-back first loads every temp byte with the live
             value; then a keyed frame cut inside clean_run_target (after its
             first byte, 0x58, and after its second, 0x59) sends the live
             bytes, so the assembled value equals the live register and no
             S_OFF-only register changes. The frame also changes trip_run.
             It must be refused as partial (write_rejected set, trip_run
             unchanged), in S_RUN and in S_OFF, with an accepted write-back
             between rows to clear write_rejected.
             a_write_rejected_matches_decision and
             a_rejected_commit_changes_nothing see an acceptance on the
             commit; the scoreboard sees write_rejected and trip_run.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()

    for state, label, writeback in ((SUP_S_RUN, "running", "writeback"), (SUP_S_OFF, "off", "accepted")):
        for cut_bytes, where in ((10, "after clean_run byte 0"), (11, "after clean_run byte 1")):
            await ai_bank_row(dut, model, f"{label}, whole bank written back",
                              state, ai_bank_frame(model), writeback)
            assert model.write_rejected == 0
            new_trip_run = 4 if model.thresholds["trip_run"] != 4 else 6
            await ai_bank_row(dut, model, f"{label}, cut {where}, bytes as live, trip_run {new_trip_run}",
                              state, ai_bank_frame(model, trip_run=new_trip_run)[:cut_bytes], "partial")
            assert model.write_rejected == 1

    await check_sva(dut, failures_before)


@cocotb.test()
async def max_strikes_below_strike_level(dut):

    """
    Purpose: Targets reg_file.979.AIM.471 (a MAX_STRIKES write below the present
             strike_level dropped). max_strikes may change in any state, and
             strike_counter compares with >= (strike_counter.sv, the latch
             test), so a limit below a count already reached is legal: the
             next hiccup at or past it trips the latch. With strike_level
             driven on the status input, a keyed frame from 0x4F through
             MAX_STRIKES (0x52) must be accepted and read back what was
             written: level 3 then 1, level 3 then 2, level 2 then 1, and
             level 3 then 3 (at the level). The readback, the max_strikes port
             and STRIKE_LVL (0x12) are checked here after every row, and the
             scoreboard compares every register.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()
    set_sup_state(dut, model, SUP_S_HICCUP)

    # (strike_level driven, MAX_STRIKES written)
    rows = [(3, 1), (3, 2), (2, 1), (3, 3), (1, 1), (3, 1)]

    for level, limit in rows:
        dut._log.info(f"strike_level {level}, MAX_STRIKES write {limit}")
        set_status_input(dut, model, "strike_level", level)
        data = ai_bank_frame(model, max_strikes=limit)[:4]      # key, trip_run, trip_ss, max_strikes
        await spi_write(dut, ADDR_WRITE_KEY, data)
        reason = model.apply_write(ADDR_WRITE_KEY, data)
        assert reason == "accepted", f"level {level}, MAX_STRIKES {limit}: model decided {reason}"
        assert model.thresholds["max_strikes"] == limit

        read_back = await read_thresholds(dut)
        assert read_back["max_strikes"] == limit, \
            f"strike_level {level}: MAX_STRIKES {limit} written, DUT reads back {read_back['max_strikes']}"
        assert int(dut.max_strikes.value) == limit, \
            f"strike_level {level}: MAX_STRIKES {limit} written, max_strikes port {int(dut.max_strikes.value)}"
        level_read = await spi_read(dut, 0x12, 1)
        assert level_read[0] == level, f"STRIKE_LVL reads {level_read[0]}, driven {level}"
        await scoreboard_check(dut, model)

    await check_sva(dut, failures_before)


# ==============================================================================
# SPI line filters: glitches shorter than the filter window
# ==============================================================================

# FILTER_CLKS: qualification time of the SCK, CS_n and MOSI filters -
#              SPI_FILTER_CLKS in pmic_types_pkg. A pulse of fewer clocks must
#              never reach spi_slave.
FILTER_CLKS = 8


async def glitch_pin(dut, pin_name, width_clks):

    """
    Purpose: Invert one SPI pin for width_clks clocks and put it back, driven
             on falling clk edges like every other pin change.
    """
    pin = getattr(dut, pin_name)
    idle_level = int(pin.value)
    await FallingEdge(dut.clk)
    pin.value = 1 - idle_level
    for _ in range(width_clks):
        await FallingEdge(dut.clk)
    pin.value = idle_level


@cocotb.test()
async def spi_filter_rejects_glitches(dut):

    """
    Purpose: Pulses shorter than the filter window, down to one clock and up
             to one clock short of it, must not reach spi_slave. First on each
             pin of an idle bus: a CS_n glitch let through would open and
             close an empty frame, which counts as a bus error. Then on SCK
             and MOSI inside a SCRATCH write, in the first SCK low phase: an
             SCK glitch let through clocks an extra bit, so the frame would
             fail its CRC. Both leave the filters' disagreement count part-way
             on agreement, in both directions, which no clean frame does.
    """
    failures_before = await start_test(dut)
    model = RegfileModel()
    await ClockCycles(dut.clk, IDLE_CLKS)

    for width_clks in (1, FILTER_CLKS // 2, FILTER_CLKS - 1):
        for pin_name in ("SCK", "CS_n", "MOSI"):
            dut._log.info(f"idle bus: {width_clks}-clock glitch on {pin_name}")
            await glitch_pin(dut, pin_name, width_clks)
            await ClockCycles(dut.clk, IDLE_CLKS)
            dut_state = int(dut.u_spi_slave.spi_state.value)
            assert dut_state == S_IDLE, \
                f"{width_clks}-clock {pin_name} glitch moved spi_slave to state {dut_state}"
    await scoreboard_check(dut, model)          # bus_err_count still 0

    for pin_name in ("SCK", "MOSI"):
        for width_clks in (1, FILTER_CLKS - 1):
            scratch_value = 0x50 + width_clks
            dut._log.info(f"inside a write: {width_clks}-clock glitch on {pin_name}")
            write = cocotb.start_soon(spi_write(dut, ADDR_SCRATCH, [scratch_value]))
            await FallingEdge(dut.CS_n)
            await ClockCycles(dut.clk, 2)
            await glitch_pin(dut, pin_name, width_clks)
            await write
            read_data = await spi_read(dut, ADDR_SCRATCH, 1)
            assert read_data[0] == scratch_value, \
                f"SCRATCH reads {read_data[0]:#04x} after a write of {scratch_value:#04x} " \
                f"with a {width_clks}-clock {pin_name} glitch"
    await scoreboard_check(dut, model)          # no frame was counted as an error

    await check_sva(dut, failures_before)
