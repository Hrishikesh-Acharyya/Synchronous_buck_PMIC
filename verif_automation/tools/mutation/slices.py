#!/usr/bin/env python3
#
# Filename:         slices.py
#
# File Description: The named fast slices of the cocotb suites, for the
#                   two-pass mutation run (run_mutation.py --two-pass). A
#                   slice is a short list of the suite's own tests, unchanged,
#                   run in the suite's own order, with the same random seed,
#                   plus a shorter random walk. Pass 1 runs every mutant on
#                   its target's slice; only the mutants the slice does not
#                   kill are run again, on the whole suite, in pass 2.
#
#                   Why a kill on the slice is a kill:
#                     - every test in a slice is a test of the full suite,
#                       the same function with the same parameters; cocotb
#                       (1.9) reseeds Python's random generator at the start
#                       of every test from the run's seed and the test's own
#                       name, so a test draws the same values whichever other
#                       tests run before it;
#                     - every test starts from its suite's common start
#                       (start_test() for host_if, board.start() for
#                       pmic_top): idle inputs and a reset, so a test does not
#                       depend on the one before it. The suite's first test
#                       is always in the slice, because pmic_top's runs the
#                       once-per-simulation power-on pre-roll;
#                     - random_walk is the one test that draws random values.
#                       With fewer events it draws the same first events as
#                       the full suite's walk (same seed, same name), and
#                       runs the same scoreboard every SCOREBOARD_EVERY
#                       events, so the short walk is the full walk's first
#                       events and a closing scoreboard;
#                     - the slice is run on the unmutated RTL first and must
#                       pass, as every target must, so a test that fails on
#                       a mutant fails because of the mutant.
#                   What a slice cannot decide, pass 2 decides on the whole
#                   suite: a survivor, a timeout, a mutant caught only by a
#                   lost cover (the slice hits fewer covers than the suite),
#                   and a kill with no failing check named in the log.
#                   Also a kill by the short walk alone when the walk failed
#                   after its last event (past_cut): its closing checks run
#                   on a state the whole suite's walk never stops at, so that
#                   failure is not known to be the whole suite's.
#
#                   How the tests were chosen: from the module records
#                   (evidence/mutation/<module>.json) and the newest
#                   whole-suite run, every mutant a test of the present
#                   suite has killed, with the tests that failed on it; a
#                   greedy cover then takes, one at a time, the test that
#                   kills the most mutants not yet killed per second of its
#                   run, while that is at least 0.3 mutants a second. The
#                   suite's first test is always kept. top_fast, where the
#                   records hold too few kills by that suite, keeps its
#                   shortest tests and a few the kills favour (its "about").
#                   The tests and their
#                   reason are kept here, so a run's record names the slice
#                   it used and the slice can be read back.
#
#                   Usage: slices.py NAME     the make variables that run the
#                                             slice, for sim/Makefile, e.g.
#                            make -C ../sim tb_host_if $(python3 tools/mutation/slices.py host_if_fast)
#                          slices.py --list   every slice, its target and size
#
# Global variables: SLICES, DEFAULT, SUITES, CUT, END_OF_EVENTS - see below

import hashlib
import json
import pathlib
import re
import sys

# REPO: the repository root, three levels up from verif_automation/tools/mutation/
REPO = pathlib.Path(__file__).resolve().parents[3]

# SUITES: the cocotb test file of each target that has a slice
SUITES = {
    "tb_host_if": REPO / "tb" / "telemetry" / "host_if" / "test_host_if.py",
    "tb_top_cocotb": REPO / "tb" / "top" / "pmic_top" / "test_pmic_top.py",
}

# SLICES: name -> the target it slices, the suite's tests it keeps, the make
#         variables it sets (the shorter random walk), and why
SLICES = {
    "host_if_fast": {
        "target": "tb_host_if",
        "tests": [
            "idle_bus_after_reset", "read_identity_register", "write_scratch_read_back",
            "thresholds_reset_defaults", "scratch_through_model", "threshold_writes_through_model",
            "bank_writeback_while_running", "control_writes_through_model", "watchdog_through_model",
            "telemetry_through_model", "timestamp_coherent_across_carry", "fault_record_clear_pulse",
            "broken_frames_through_model", "arm_key_lapses", "bus_error_counter_saturates",
            "reset_mid_transaction", "miso_first_bit_and_wdata", "wdata_holds_between_strobes",
            "reset_with_sck_high", "time_first_byte_live_counter", "bus_err_high_byte",
            "time_2_first_byte_live_counter", "key_and_control_flags_third_pass",
            "key_registers_read_with_write_key_armed", "time_before_first_snapshot_after_reset",
            "key_registers_read_in_short_key_frames", "watchdog_proof_of_life_rejected_writes",
            "watchdog_expires_with_enable_pending", "watchdog_expires_with_key_armed",
            "watchdog_expires_on_disable_commit_clock", "threshold_clamp_mid_regions",
            "disable_key_write_keeps_write_key_and_timer", "switch_press_beside_armed_keys",
            "switch_press_beside_pending_control", "switch_press_on_disable_commit_clock",
            "random_walk",
        ],
        "vars": {"HOSTIF_EVENTS": "40"},
        "about": "35 directed tests of the 102 (every *_through_model walk of the reference model, the "
                 "reset, framing, key, watchdog, timestamp and switch tests that killed the most "
                 "spi_slave and reg_file mutants per second in the records: about 89% of the recorded "
                 "kills) and random_walk cut to its first 40 of 400 events; about 13% of the suite's "
                 "run time",
    },
    "top_fast": {
        "target": "tb_top_cocotb",
        "tests": [
            "reset_is_safe", "power_up_to_run_and_pgood", "pwm_passed_and_capped",
            "overcurrent_hiccup_and_retry", "host_disable_and_enable", "max_on_lowered_while_running",
            "modulator_stall", "spi_pause_shorter_than_timeout", "host_access_while_disabled",
            "status_in_hiccup", "fault_time_is_episode_start", "fault_log_ignores_undebounced_flags",
            "fault_log_ignores_sub_window_overcurrent", "fault_log_soft_start_overcurrent",
            "a_telemetry_counters_off_and_soft_start", "c_fault_flags_otp_uvlo_debounced",
            "gate_ramp_steps_after_each_pulse", "gate_ramp_slower_than_default_step", "gate_max_on_zero_write",
            "gate_pwm_through_host_disable", "g_window_sample_instant_and_trip_latency",
            "g_ramp_end_handover_to_the_clock", "g_first_run_sample_and_fcount_ss_after_ramp",
            "i_duty_count_takes_a_pulse_on_its_own_clock",
            "random_walk",
        ],
        "vars": {"TOPCOCO_EVENTS": "4"},
        "about": "24 directed tests of the 80: every test that took 30 s or less in the unmutated run "
                 "(power-up, PWM pass and cap, hiccup, host access, status, fault log, telemetry, gate and "
                 "window tests), power_up_to_run_and_pgood and three the records' kills favour "
                 "(host_disable_and_enable, fault_time_is_episode_start, c_fault_flags_otp_uvlo_debounced) - "
                 "the records hold too few whole-suite kills of this suite for a cover of their own - and "
                 "random_walk cut to its first 4 of 12 events; about 12% of the suite's run time",
    },
}

# DEFAULT: the slice a two-pass run uses for each target, when none is named
DEFAULT = {"tb_host_if": "host_if_fast", "tb_top_cocotb": "top_fast"}

# CUT: the test a slice's variable shortens, by variable - the random walk's event count
CUT = {"HOSTIF_EVENTS": "random_walk", "TOPCOCO_EVENTS": "random_walk"}

# END_OF_EVENTS: the line both suites' random_walk logs once its last event is done, before its closing
#                checks (host_if: one more scoreboard read, then the SVA count; pmic_top: the SVA count)
END_OF_EVENTS = "random_walk: events drawn per kind"


def suite_order(target):
    """Purpose: the test names of a target's cocotb suite, in the order the suite runs them."""
    text = SUITES[target].read_text()
    return re.findall(r"@cocotb\.test\([^)]*\)\s*\n\s*async def (\w+)", text)


def check(name):

    """
    Purpose: Fail (SystemExit) unless the slice exists and every test it
             keeps is still a test of its suite - a renamed test would
             otherwise be left out silently, or make cocotb stop.
    """
    if name not in SLICES:
        sys.exit(f"no slice named {name} - slices: {', '.join(sorted(SLICES))}")
    s = SLICES[name]
    known = set(suite_order(s["target"]))
    missing = [t for t in s["tests"] if t not in known]
    if missing:
        sys.exit(f"slice {name}: not tests of {SUITES[s['target']].name} any more: {', '.join(missing)}")
    # the suite's first test is kept too: a suite may do a once-per-simulation step in its first test (the
    # whole-supervisor suite's power-on pre-roll), and the slice's tests must then start as they do in the suite
    first = suite_order(s["target"])[0]
    if first not in s["tests"]:
        sys.exit(f"slice {name}: leaves out {first}, the first test of {SUITES[s['target']].name}")


def tests(name):
    """Purpose: the slice's tests in the suite's own order (cocotb runs a TESTCASE list in the order given)."""
    order = suite_order(SLICES[name]["target"])
    keep = set(SLICES[name]["tests"])
    return [t for t in order if t in keep]


def make_vars(name):
    """Purpose: the sim/ make variables that run the slice: TESTCASE (read by cocotb) and the slice's own."""
    return [f"TESTCASE={','.join(tests(name))}"] + [f"{k}={v}" for k, v in sorted(SLICES[name]["vars"].items())]


def past_cut(name, log, test):

    """
    Purpose: True when test is the walk the slice shortens (CUT) and, in the
             cocotb log text log, it failed after its last event: in its
             closing checks, which the whole suite's longer walk runs only
             after more events, on a different state. Such a failure is the
             slice's alone - it is not known to fail the whole suite - so a
             mutant killed by nothing else is run again in pass 2. A failure
             inside the walk's events is the whole walk's too: the short
             walk's events are the long walk's first events, drawn from the
             same seed, with the same checks after each one. A failure line
             that cannot be found counts as past the cut.
    """
    if test not in {CUT[k] for k in SLICES[name]["vars"] if k in CUT}:
        return False
    end = re.search(rf"cocotb\.regression\s+{re.escape(test)} failed\b", log)
    if not end:
        return True
    begin = log.rfind(f"running {test} ", 0, end.start())
    return END_OF_EVENTS in log[max(begin, 0):end.start()]


def digest(name):
    """Purpose: a short hash of what the slice runs, so a continued run can refuse a slice that has changed."""
    s = SLICES[name]
    text = json.dumps({"target": s["target"], "tests": tests(name), "vars": s["vars"]}, sort_keys=True)
    return hashlib.sha1(text.encode()).hexdigest()[:12]


def describe(name):
    """Purpose: one line naming the slice, its size and its variables, for reports and records."""
    s = SLICES[name]
    return (f"{name} ({len(s['tests'])} of the {len(suite_order(s['target']))} tests of {s['target']}"
            + "".join(f", {k}={v}" for k, v in sorted(s["vars"].items())) + f"; {digest(name)})")


def main():
    """Purpose: print a slice's make variables, or list the slices."""
    if len(sys.argv) != 2:
        sys.exit("usage: slices.py NAME | --list")
    if sys.argv[1] == "--list":
        for name in sorted(SLICES):
            check(name)
            print(describe(name) + ("  [default]" if DEFAULT.get(SLICES[name]["target"]) == name else ""))
            print(f"    {SLICES[name]['about']}")
        return
    check(sys.argv[1])
    print(" ".join(make_vars(sys.argv[1])))


if __name__ == "__main__":
    main()
