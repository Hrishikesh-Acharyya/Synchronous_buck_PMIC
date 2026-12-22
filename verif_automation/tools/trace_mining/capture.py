#!/usr/bin/env python3
#
# Filename:         capture.py
#
# File Description: Trace capture for the trace miner: runs a module's
#                   passing simulations with a VCD dumped, and writes a
#                   manifest of what was captured. Two sources:
#
#                     testbench  the module's own SystemVerilog testbench
#                                (make -C sim tb_<module>) with WAVES=1, which
#                                every module testbench already honours: the
#                                Makefile passes +WAVES, the testbench calls
#                                $dumpvars, and the build already carries
#                                --trace. Nothing in the testbench or the RTL
#                                is edited; only the build folder is new.
#                     shadow     the differential harness's seeded
#                                constrained-random stimulus
#                                (tools/shadow), where the module has a
#                                stimulus profile: the same cocotb build with
#                                VERILATOR_TRACE=1 in its make variables, so
#                                cocotb's Verilator flow adds --trace and the
#                                simulation dumps dump.vcd. The model it
#                                steps is a stand-in
#                                that leaves every output undefined (None):
#                                nothing is compared, only the stimulus runs.
#
#                   A trace is kept only from a run that passed: the
#                   testbench with verdict PASS (or INCONCLUSIVE - every
#                   assertion held, a cover was not hit), the harness with
#                   every seed run. A failing run is not a picture of the
#                   design's intended behaviour, so nothing is mined from it.
#
#                   From each VCD the manifest names the DUT's scope - a
#                   scope that holds every port of the module's contract and
#                   is named as the testbench names its instance of the
#                   module (or, for the harness, as the module itself, the
#                   top level) - and the variables in it: its ports, its
#                   internal named signals and registers, and the
#                   parameters and localparams with the values the run was
#                   built with. Child scopes (a bound checker, a submodule)
#                   are left out: the miner works on the module's own names.
#
#                   Saturation. One run of the shadow stimulus is rarely
#                   enough to show everything the module does, so the
#                   capture runs in rounds: the testbench first, then the
#                   shadow stimulus with the profile's seeds and length, then
#                   round after round with fresh seeds and longer runs (each
#                   round's clocks per seed GROW times the last, up to
#                   MAX_SEED_CYCLES), measuring after each round what the
#                   traces reached (quality.py: the values of every small
#                   signal and state register, the rise and fall of every
#                   bit, the range of every vector, every step of a state
#                   or small register, every pair of values of two 1-bit
#                   signals). It stops when PATIENCE rounds in a row add
#                   nothing new (saturated), or at the round cap, or at the
#                   clock cap, and records when and why. A testbench that
#                   draws random numbers ($urandom, $random, randomize) is
#                   run again with a new RANDOM_SEED in every round too; a
#                   directed one gives the same trace every time and is run
#                   once.
#
#                   Output, under verif_automation/build/trace_mining/<module>/:
#                     tb/ and shadow/  the builds, each round's VCD
#                     traces.json      the manifest the miner reads
#                     quality.json     the trace-quality report (quality.py),
#                     quality.md       with the saturation history
#
#                   Usage: capture.py --module pgood_gen [--no-shadow] [--seed N]
#                                     [--seeds N] [--cycles N] [--rounds N]
#                                     [--patience N] [--grow N] [--max-seed-cycles N]
#                                     [--max-clocks N] [--no-saturate]
#
# Global variables: HERE, REPO, OUT, CONTRACT, SHADOW, LOCALPARAM, NULL_MODEL,
#                   SATURATION, TB_RANDOM - see below

import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "shadow"))
sys.path.insert(0, str(HERE.parent / "mutation"))
import vcd as V  # noqa: E402
import quality as Q  # noqa: E402
import run_shadow as RS  # noqa: E402
import stimulus  # noqa: E402
import run_mutation as R  # noqa: E402

# REPO: the repository root
REPO = R.REPO
# OUT: where the captures go, in build/ which git ignores: OUT/<module>/
OUT = REPO / "verif_automation" / "build" / "trace_mining"
# CONTRACT: where make contract writes the contracts (the ports and parameters)
CONTRACT = REPO / "verif_automation" / "build" / "contract"
# SHADOW: the differential harness's folder (its Makefile is the cocotb suite)
SHADOW = HERE.parent / "shadow"
# LOCALPARAM: a localparam's name in the RTL text (comments blanked first)
LOCALPARAM = re.compile(r"\blocalparam\b[^;=]*?\b([A-Za-z_]\w*)\s*=")
# SATURATION: the saturation loop's defaults (each a command-line option):
#   rounds           the most shadow rounds (the first is the profile's own size)
#   patience         rounds in a row that add no new feature before it stops
#   grow             each round's clocks per seed, times the last round's
#   max_seed_cycles  the most clocks per seed in a round
#   max_clocks       the most clocks over every trace together
SATURATION = {"rounds": 8, "patience": 2, "grow": 2, "max_seed_cycles": 32000, "max_clocks": 600000}
# TB_RANDOM: a testbench that draws random numbers, so another seed gives another trace
TB_RANDOM = re.compile(r"\$urandom|\$random\b|\brandomize\s*\(|\$dist_")
# NULL_MODEL: the stand-in shadow model for a stimulus-only run - every output
#             left undefined, so the harness drives the inputs and compares
#             nothing. {outputs} is the dict literal of the unit's outputs.
NULL_MODEL = '''#
# Filename:         null_model.py
#
# File Description: Stimulus-only stand-in for the trace miner's capture:
#                   every output is left undefined (None), so the harness
#                   compares nothing. Written by tools/trace_mining/capture.py.
#
# Global variables: OUTPUTS - the unit's outputs

OUTPUTS = {outputs}


class ShadowModel():

    """Purpose: A model that predicts nothing."""

    def __init__(self, params):

        """Purpose: Nothing to keep."""
        self.params = params

    def reset(self):

        """Purpose: No state."""
        return None

    def step(self, inputs):

        """Purpose: Every output undefined."""
        return {{name: None for name in OUTPUTS}}
'''
# COCOTB: since: the modules a cocotb suite tests, with the sim target that runs the suite - the
#         modules whose testbench is not a SystemVerilog module testbench. pmic_top's own sim
#         target is tb_top, the plain-Verilog integration testbench, which binds no checker; its
#         cocotb suite (tb_top_cocotb) binds pmic_top_sva, so that is the run captured for it.
COCOTB = {"reg_file": "tb_host_if", "spi_slave": "tb_host_if", "pmic_top": "tb_top_cocotb"}
# COCOTB_SUITES: since: each cocotb sim target's suite, and the default slice of it a capture runs:
#   top        the result name (the build folder TBBUILD/sv/<top>/)
#   dir        the suite's folder: its Makefile, test module (test) and toplevel SystemVerilog file
#   toplevel   the toplevel module, the root of every scope in its VCD
#   events     the make variable of sim/mk/cocotb.mk that sets random_walk's events in the suite run
#   tests      the directed tests the first trace runs (cocotb's TESTCASE), in the suite's own order -
#              the whole suite is far longer than the miner's traces (host_if: 102 tests, about 18
#              million clocks; pmic_top: about 100 million, a board event costs milliseconds), so a
#              capture runs a slice: for host_if every directed test of at most about 1.1 ms of
#              simulated time in a full run (38 tests, about 0.86 million clocks); for pmic_top the
#              reset and SPI-pause tests, a power-up to run with PGOOD qualified and dropped, the
#              PWM passed and capped, and an overcurrent hiccup and retry (about 5.2 million clocks;
#              without the PGOOD test PGOOD never rose in the traces). random_walk is added with
#              first_events events (0: left out), and every later round reruns random_walk alone
#              with a new seed and rerun_events events (pmic_top: none by default - one board event
#              costs 1 to 100 ms, and four came to about 2.4 million clocks).
#              All of it is set by capture.py's --cocotb-* options and recorded in quality.md.
#   vars       make variables for the suite (none: it runs as make -C sim runs it, with every
#              checker bound; --cocotb-checkers top builds pmic_top with pmic_top_sva alone, the
#              suite's own lean set, about ten times faster)
#   shallow    trace the module's instance and its bound checker one level each, not the blocks
#              below it (pmic_top: the whole supervisor would make the VCD about four times larger)
#   reset      the reset the module's checker reads, where the contract names none it sees:
#              pmic_top's pin rst_n_pin is asynchronous, and its checker, like every block, reads
#              the synchronised rst_n (reset_sync's output)
COCOTB_SUITES = {
    "tb_host_if": {
        "top": "host_if_tb", "dir": "tb/telemetry/host_if", "test": "test_host_if.py",
        "toplevel": "host_if_wrapper", "events": "HOSTIF_EVENTS", "first_events": 30, "rerun_events": 60,
        "vars": {}, "reset": None,
        "tests": ["idle_bus_after_reset", "read_identity_register", "crc8_model_check", "write_scratch_read_back",
                  "bad_crc_write_rejected", "thresholds_reset_defaults", "clamp_model_check", "scratch_through_model",
                  "telemetry_through_model", "timestamp_coherent_across_carry", "fault_record_clear_pulse",
                  "bus_error_counter_saturates", "miso_first_bit_and_wdata", "crc_remainder_top_bit",
                  "wdata_holds_between_strobes", "reset_restarts_idle_timeout", "reset_with_sck_high",
                  "time_first_byte_live_counter", "bus_err_high_byte", "fault_clear_first_byte",
                  "time_2_first_byte_live_counter", "fault_clear_alone_at_each_speed",
                  "time_before_first_snapshot_after_reset", "reset_with_disable_key_armed",
                  "key_registers_read_in_short_key_frames", "watchdog_expires_on_write_clock",
                  "watchdog_expires_with_enable_pending", "watchdog_expires_with_disable_pending",
                  "watchdog_expires_on_abort_clock", "watchdog_expires_on_enable_commit_clock",
                  "watchdog_expires_with_scratch_pending", "watchdog_expires_on_disable_commit_clock",
                  "arm_timer_under_veto_and_other_writes", "switch_press_beside_armed_keys",
                  "switch_press_beside_pending_control", "switch_press_on_disable_commit_clock",
                  "write_key_register_refuses_disable_key", "ftime0_first_bit_on_miso"]},
    "tb_top_cocotb": {
        "top": "pmic_top_cocotb", "dir": "tb/top/pmic_top", "test": "test_pmic_top.py",
        "toplevel": "pmic_top_harness", "events": "TOPCOCO_EVENTS", "first_events": 0, "rerun_events": 0,
        "vars": {}, "reset": {"port": "rst_n", "active": 0}, "shallow": True,
        "tests": ["reset_is_safe", "power_up_to_run_and_pgood", "pwm_passed_and_capped",
                  "overcurrent_hiccup_and_retry", "spi_pause_shorter_than_timeout"]},
}
# COCOTB_SLICE: since: the slice options a capture was given (capture.py's --cocotb-* options; None
#               keeps each suite's default above)
COCOTB_SLICE = {"tests": None, "events": None, "rerun_events": None, "checkers": None}
# SYSTEM: since: the cocotb suite whose run is the real system - pmic_top inside its board model - from
#         which --in-system takes a trace of each of pmic_top's instances of a block
SYSTEM = "tb_top_cocotb"
# IN_SYSTEM: since: the --in-system options: on, the most instances traced, the directed tests (None:
#            the system suite's default slice)
IN_SYSTEM = {"on": False, "max": 4, "tests": None}
# TEST_DEF: since: a cocotb test's name in its test module (`@cocotb.test(...)` then `async def name`)
TEST_DEF = re.compile(r"@cocotb\.test\([^)]*\)\s*\n(?:@[^\n]*\n)*async def (\w+)")


def contract_of(module):

    """Purpose: The module's contract from make contract (its ports and parameters)."""
    f = CONTRACT / f"{module}.json"
    if not f.exists():
        sys.exit(f"{module}: no contract in {f.relative_to(REPO)} - run make contract first")
    return f, json.loads(f.read_text())


def localparams(contract):

    """Purpose: The names of the module's localparams, read from its RTL file - names only, nothing else."""
    text = (REPO / contract["file"]).read_text(errors="replace")
    text = re.sub(r"/\*.*?\*/|//[^\n]*", " ", text, flags=re.S)
    return sorted(set(LOCALPARAM.findall(text)))


def instance_names(module):

    """
    Purpose: The names the module's own testbench gives its instances of the
             module (`<module> #(...) <name> (`), read from the testbench
             file - names only. Empty when there is no such file.
    """
    _, top = R.target_of(module)
    files = sorted((REPO / "tb").rglob(f"{top}.sv"))
    # since: a module a cocotb suite tests is named by the suite's toplevel SystemVerilog file
    if module in COCOTB:
        files = [REPO / COCOTB_SUITES[COCOTB[module]]["dir"] / f"{COCOTB_SUITES[COCOTB[module]]['toplevel']}.sv"]
    if not files:
        return []
    text = re.sub(r"/\*.*?\*/|//[^\n]*", " ", files[0].read_text(errors="replace"), flags=re.S)
    rx = re.compile(rf"\b{re.escape(module)}\s*(?:#\s*\((?:[^()]|\([^()]*\))*\))?\s*(\w+)\s*\(")
    return rx.findall(text)


def dut_scope(vcd, ports, module, names=None):

    """
    Purpose: The VCD scope that holds the module under test: among the
             scopes whose variables include every port of the contract (the
             testbench's own top and a bound checker may too), the one named
             as the testbench names its instance of the module, or named as
             the module itself (the harness's top level); failing both, the
             one holding the most of the module's other names. Returns its
             dotted path, or None.
    """
    scopes = vcd.scopes()
    found = [s for s, vs in scopes.items() if set(ports) <= {v.name for v in vs}]
    # since: names, when given, are the instance names to look for (a trace of the real system, system_trace())
    names = set(names) if names is not None else set(instance_names(module)) | {module}
    named = [s for s in found if s.split(".")[-1] in names]
    if named:
        return min(named, key=lambda s: (s.count("."), s))
    return min(found, key=lambda s: (-len(scopes[s]), s.count("."), s)) if found else None


def dut_scopes(vcd, ports, module, names=None):

    """
    Purpose: Since: every VCD scope that holds an instance of the module -
             the one dut_scope() picks first, then every other scope that
             holds every port of the contract and is named as the testbench
             names one of its instances of the module (a testbench may
             build the module twice, with other parameters: input_debounce's
             u_dut_sym). Returns a list of dotted paths (empty for none).
    """
    first = dut_scope(vcd, ports, module, names)
    if first is None:
        return []
    scopes = vcd.scopes()
    names = set(names) if names is not None else set(instance_names(module))
    more = sorted(s for s, vs in scopes.items() if s != first and s.split(".")[-1] in names
                  and set(ports) <= {v.name for v in vs})
    return [first] + more


def describe(vcd_path, contract, scope=None):

    """
    Purpose: What one VCD holds of the module: its scope, and for each
             variable directly in it the name, width and role (input,
             output, internal, parameter or localparam), with the
             parameters' values read at the first clock edge. Raises
             SystemExit when no scope holds the module's ports.
    """
    vcd = V.Vcd(vcd_path)
    ports = {p["name"]: p["direction"] for p in contract["ports"]}
    # since: scope, when given, names the instance to describe (dut_scopes())
    scope = scope or dut_scope(vcd, ports, contract["unit"])
    if scope is None:
        sys.exit(f"{vcd_path}: no scope holds every port of {contract['unit']} ({', '.join(ports)})")
    params = {p["name"] for p in contract["parameters"]}
    locs = set(localparams(contract))
    vars_ = {}
    for v in vcd.scopes()[scope]:
        if v.kind == "real" or v.name in vars_:
            continue
        role = (ports.get(v.name) or ("parameter" if v.name in params else "localparam" if v.name in locs
                                      else "internal"))
        vars_[v.name] = {"name": v.name, "width": v.width, "role": role, "code": v.code}
    consts = [x for x in vars_.values() if x["role"] in ("parameter", "localparam")]
    values = {}
    clock_var = next((v for v in vcd.scopes()[scope] if v.name == clock_of(contract)), None)
    if consts and clock_var is not None:
        for _, sample in vcd.samples(clock_var, [x["code"] for x in consts]):
            values = {x["name"]: V.to_int(sample[x["code"]], x["width"]) for x in consts}
            break
    return {"scope": scope, "variables": list(vars_.values()), "parameters": values}


def clock_of(contract):

    """Purpose: The clock port of a module, as the shadow harness finds it (its profile, else its name)."""
    _, profile = RS.profile_of(contract["unit"])
    return stimulus.clock_and_reset(contract, profile)[0]


def reset_of(contract):

    """Purpose: The reset as {"port", "active"}, as the shadow harness finds it, or None."""
    _, profile = RS.profile_of(contract["unit"])
    r = stimulus.clock_and_reset(contract, profile)[1]
    # since: a cocotb suite may name the reset the module's checker reads (pmic_top's synchronised rst_n)
    if contract["unit"] in COCOTB and COCOTB_SUITES[COCOTB[contract["unit"]]]["reset"]:
        return dict(COCOTB_SUITES[COCOTB[contract["unit"]]]["reset"])
    return {"port": r["port"], "active": int(r["active"])} if r else None


def tb_random(module):

    """Purpose: True when the module's SystemVerilog testbench draws random numbers, so a new seed gives a new trace."""
    _, top = R.target_of(module)
    files = sorted((REPO / "tb").rglob(f"{top}.sv"))
    # since: a cocotb suite's later rounds rerun its random_walk with a new seed, when they run any events
    if module in COCOTB:
        return cocotb_slice(module)["rerun_events"] > 0
    return bool(files) and bool(TB_RANDOM.search(re.sub(r"/\*.*?\*/|//[^\n]*", " ",
                                                         files[0].read_text(errors="replace"), flags=re.S)))


def tb_trace(module, out, seed, label="testbench"):

    """
    Purpose: Run the module's own testbench with WAVES=1 into out/tb and
             return the trace's record (None, with the reason, when the
             module has no SystemVerilog testbench or the run did not pass).
             The VCD is moved to out/tb/<label>.vcd, so a later seed's run
             does not overwrite it.
    """
    target, top = R.target_of(module)
    # since: a module a cocotb suite tests is captured from the suite (cocotb_trace())
    if module in COCOTB:
        return cocotb_trace(module, out, seed, label, rerun=label != "testbench")
    if target != f"tb_{module}":
        return None, f"its testbench is {target}, not a SystemVerilog module testbench: not captured"
    build = out / "tb"
    start = time.time()
    cmd = ["make", "-s", "-C", str(REPO / "sim"), target, f"SV_DIR={REPO / 'rtl-systemverilog'}",
           f"TBBUILD={build}", "QUIET=1", "NOFAIL=1", "COLOR=0", "WAVES=1"]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   env={**os.environ, "MAKEFLAGS": "", "RANDOM_SEED": str(seed)})
    d = build / "sv" / top
    res = (d / "result.tsv").read_text().split("\t") if (d / "result.tsv").exists() else []
    verdict = res[2] if len(res) > 2 else "none"
    vcd = d / f"{top}.vcd"
    if verdict not in ("PASS", "INCONCLUSIVE"):
        return None, f"the testbench run gave verdict {verdict}: not mined"
    if not vcd.exists():
        return None, f"the testbench ran but wrote no VCD ({vcd.name}): does it honour +WAVES?"
    kept = build / f"{label}.vcd"
    vcd.replace(kept)
    vcd = kept
    return {"name": label, "kind": "testbench", "target": target, "vcd": str(vcd.relative_to(REPO)),
            "verdict": verdict, "seed": seed, "secs": round(time.time() - start, 1),
            "command": f"make -C sim {target} WAVES=1 (RANDOM_SEED={seed})"}, ""


def cocotb_slice(module):

    """
    Purpose: Since: the slice of the module's cocotb suite a capture runs -
             {"target", "tests", "events", "rerun_events", "checkers",
             "missing"}: the suite's defaults (COCOTB_SUITES) with the
             command line's --cocotb-* options over them. "tests" are the
             directed tests the first trace runs, each checked against the
             suite's test module (a name it does not define is left out and
             listed in "missing"); "all" runs every test the module defines
             but random_walk.
    """
    target = COCOTB[module]
    suite = COCOTB_SUITES[target]
    defined = TEST_DEF.findall((REPO / suite["dir"] / suite["test"]).read_text(errors="replace"))
    asked = COCOTB_SLICE["tests"]
    if asked in (None, "default"):
        asked = suite["tests"]
    elif asked == "all":
        asked = [t for t in defined if t != "random_walk"]
    elif isinstance(asked, str):
        asked = [t.strip() for t in asked.split(",") if t.strip()]
    tests = [t for t in asked if t in defined and t != "random_walk"]
    pick = lambda k, d: d if COCOTB_SLICE[k] is None else COCOTB_SLICE[k]  # noqa: E731
    checkers = pick("checkers", suite["vars"].get("CHECKERS", "all"))
    return {"target": target, "tests": tests, "events": int(pick("events", suite["first_events"])),
            "rerun_events": int(pick("rerun_events", suite["rerun_events"])), "checkers": checkers,
            "missing": [t for t in asked if t not in defined]}


def trace_scopes(module):

    """
    Purpose: Since: the scopes a cocotb capture traces - each instance of
             the module under the suite's toplevel, with everything below it
             (its bound checker), and the packages. Everything else in the
             build (the testbench's own wrapper, the board model, the other
             blocks) is left out of the VCD, which keeps it a fraction of
             the size. Returns (scope pattern, levels or None) pairs, as
             Verilator's tracing_on -scope and -levels take them.
    """
    suite = COCOTB_SUITES[COCOTB[module]]
    # - a suite marked shallow (pmic_top's: the whole supervisor) traces its instance's own scope and its bound
    # checker's only, one level each - not every block below it, which would make the VCD many times larger
    if suite.get("shallow"):
        return [(f"{suite['toplevel']}.{i}{c}", 1) for i in instance_names(module) for c in ("", ".u_sva")] \
            + [("*_pkg", None)]
    return [(f"{suite['toplevel']}.{i}*", None) for i in instance_names(module)] + [("*_pkg", None)]


def cocotb_trace(module, out, seed, label="testbench", rerun=False):

    """
    Purpose: Since: run the slice of the module's cocotb suite (cocotb_slice())
             through its sim target with a VCD dumped, into out/tb, and return
             the trace's record (None, with the reason, when the run did not
             pass). The suite runs exactly as make -C sim <target> runs it -
             run_cocotb.sh, the same sources, flags and bound checkers, the
             same verdict from result.tsv - with three things added from the
             environment only, as cocotb's own make variables: VERILATOR_TRACE=1
             (cocotb's Verilator flow adds --trace and dumps dump.vcd),
             COMPILE_ARGS naming a Verilator configuration file that traces
             only the module's instances (trace_scopes()), and TESTCASE, the
             tests of the slice (rerun: random_walk alone). RANDOM_SEED is the
             seed. Nothing in the suite, its testbench or the RTL is edited.
             The VCD is moved to out/tb/<label>.vcd.
    """
    sl = cocotb_slice(module)
    tests = [] if rerun else list(sl["tests"])
    events = sl["rerun_events"] if rerun else sl["events"]
    return run_suite(sl["target"], tests, events, trace_scopes(module), sl["checkers"], seed, out / "tb", label)


def run_suite(target, tests, events, scopes, checkers, seed, build, label):

    """
    Purpose: Since: one run of a cocotb suite's sim target with a VCD of the
             given scopes ((pattern, levels) pairs), the given directed tests
             and random_walk with events events (0: left out), the checker
             set (CHECKERS) and seed; the VCD kept as build/<label>.vcd.
             Returns (record, "") or (None, the reason), as cocotb_trace().
    """
    suite = COCOTB_SUITES[target]
    top = suite["top"]
    tests = list(tests) + (["random_walk"] if events > 0 else [])
    if not tests:
        return None, "the cocotb slice names no test to run"
    build.mkdir(parents=True, exist_ok=True)
    vlt = build / "trace_scope.vlt"
    vlt.write_text("`verilator_config\n// Written by tools/trace_mining/capture.py: trace only the module's own "
                   "scopes\ntracing_off -scope \"*\"\n"
                   + "".join(f"tracing_on -scope \"{s}\"" + (f" -levels {n}" if n else "") + "\n"
                             for s, n in scopes))
    start = time.time()
    make_vars = [f"{suite['events']}={events}"]
    env_vars = {**{k: str(v) for k, v in suite["vars"].items()}, "CHECKERS": checkers}
    cmd = ["make", "-s", "-C", str(REPO / "sim"), target, f"SV_DIR={REPO / 'rtl-systemverilog'}",
           f"TBBUILD={build}", "QUIET=1", "NOFAIL=1", "COLOR=0", *make_vars]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   env={**os.environ, "MAKEFLAGS": "", "RANDOM_SEED": str(seed), "VERILATOR_TRACE": "1",
                        "COMPILE_ARGS": str(vlt), "TESTCASE": ",".join(tests), **env_vars})
    d = build / "sv" / top
    res = (d / "result.tsv").read_text().split("\t") if (d / "result.tsv").exists() else []
    verdict = res[2] if len(res) > 2 else "none"
    xml = (d / "results.xml").read_text() if (d / "results.xml").exists() else ""
    ran = len(re.findall(r"<testcase\b", xml))
    if verdict not in ("PASS", "INCONCLUSIVE"):
        return None, f"the cocotb suite ({target}, {len(tests)} test(s)) gave verdict {verdict}: not mined"
    if ran != len(tests):
        return None, f"the cocotb suite ran {ran} of the {len(tests)} test(s) asked for: not mined"
    vcd = d / "dump.vcd"
    if not vcd.exists():
        return None, "the cocotb suite ran but wrote no dump.vcd"
    kept = build / f"{label}.vcd"
    vcd.replace(kept)
    named = ",".join(tests) if len(tests) <= 4 else f"{len(tests)} tests"
    return {"name": label, "kind": "testbench", "target": target, "suite": "cocotb",
            "vcd": str(kept.relative_to(REPO)), "verdict": verdict, "seed": seed, "tests": tests,
            "random_events": events, "checkers": checkers, "secs": round(time.time() - start, 1),
            "command": (f"make -C sim {target} {' '.join(make_vars)} (cocotb, RANDOM_SEED={seed}, VERILATOR_TRACE=1, "
                        f"CHECKERS={checkers}, TESTCASE={named})")}, ""


def system_instances(module):

    """
    Purpose: Since: the names pmic_top gives its instances of the module
             (`<module> #(...) <name> (` in its RTL file, comments blanked) -
             names only, in the file's order. Empty for pmic_top itself and
             for a module it does not instance.
    """
    if module == "pmic_top":
        return []
    text = re.sub(r"/\*.*?\*/|//[^\n]*", " ", (REPO / "rtl-systemverilog" / "pmic_top.sv").read_text(errors="replace"),
                  flags=re.S)
    rx = re.compile(rf"\b{re.escape(module)}\s*(?:#\s*\((?:[^()]|\([^()]*\))*\))?\s*(\w+)\s*\(")
    return rx.findall(text)


def system_trace(module, out, seed):

    """
    Purpose: Since: --in-system - a trace of the module as the real system
             drives it: one run of the slice of pmic_top's cocotb suite
             (SYSTEM; the tests IN_SYSTEM names, else that suite's default
             slice, and its first random_walk events), with every checker
             bound, tracing each of pmic_top's instances of the module (the
             first IN_SYSTEM["max"], in pmic_top's order) and everything
             below it. Each instance is a trace of its own (capture()'s
             keep(): the first named system, each other system_<instance>),
             of the testbench kind: it is a testbench run, of the whole
             supervisor around the block. Returns (record, "") or (None, the
             reason); the VCD is out/system/system.vcd.
    """
    insts = system_instances(module)[:IN_SYSTEM["max"]]
    if not insts:
        return None, f"pmic_top instances no {module}: no trace in the system"
    suite = COCOTB_SUITES[SYSTEM]
    tests = IN_SYSTEM["tests"]
    tests = suite["tests"] if tests in (None, "default") else [t.strip() for t in tests.split(",") if t.strip()]
    defined = TEST_DEF.findall((REPO / suite["dir"] / suite["test"]).read_text(errors="replace"))
    tests = [t for t in tests if t in defined and t != "random_walk"]
    scopes = [(f"{suite['toplevel']}.u_dut*.{i}*", None) for i in insts] + [("*_pkg", None)]
    rec, why = run_suite(SYSTEM, tests, suite["first_events"], scopes, "all", seed, out / "system", "system")
    if rec is not None:
        rec["instances"] = insts
        rec["source"] = "system"
        rec["command"] = rec["command"] + f" - the system: pmic_top's {', '.join(insts)}"
    return rec, why


def shadow_trace(module, out, contract_file, contract, seeds, cycles, first=None, label="shadow"):

    """
    Purpose: Run the shadow harness's stimulus for the module, with a model
             that compares nothing, into out/shadow with a VCD dumped, and
             return the trace's record (None, with the reason, when the
             module has no stimulus profile or the run did not finish).
             seeds, cycles and first override the profile's size; the VCD
             and the harness summary are kept as out/shadow/<label>.vcd and
             <label>_summary.json, so the next round's run (the same build,
             other seeds) does not overwrite them.
    """
    ppath, profile = RS.profile_of(module)
    if ppath is None:
        return None, f"no stimulus profile tools/shadow/profiles/{module}.json: shadow stimulus not captured"
    try:
        stimulus.clock_and_reset(contract, profile)
    except ValueError as e:
        return None, f"the shadow harness cannot drive it: {e}"
    n_seeds, n_cycles, first = RS.size(profile, seeds, cycles, first)
    sh = out / "shadow"
    sh.mkdir(parents=True, exist_ok=True)
    outputs = {p["name"]: None for p in contract["ports"] if p["direction"] == "output"}
    model = sh / "null_model.py"
    model.write_text(NULL_MODEL.format(outputs=repr(sorted(outputs))))
    flags = RS.VFLAGS + "".join(f" -G{k}={int(v)}" for k, v in (profile.get("parameters") or {}).items())
    build = sh / "sim"
    env = dict(os.environ, SHADOW_CONTRACT=str(contract_file), SHADOW_PROFILE=str(ppath), SHADOW_MODEL=str(model),
               SHADOW_OUT=str(sh), SHADOW_SEEDS=str(n_seeds), SHADOW_CYCLES=str(n_cycles),
               SHADOW_FIRST_SEED=str(first), SUITE_VARS=f"SHADOW_UNIT={module} VERILATOR_TRACE=1",
               QUIET="1", NOFAIL="1", PYTHONDONTWRITEBYTECODE="1")
    (build / "dump.vcd").unlink(missing_ok=True)
    (sh / "shadow_summary.json").unlink(missing_ok=True)
    start = time.time()
    cmd = ["bash", str(RS.RUNNER), str(build), "shadow", f"{module}_shadow", str(SHADOW), flags, *RS.rtl_sources()]
    try:
        subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=RS.RUN_TIMEOUT, cwd=REPO / "sim")
    except subprocess.TimeoutExpired:
        return None, "the shadow harness ran out of time"
    summary = sh / "shadow_summary.json"
    s = json.loads(summary.read_text()) if summary.exists() else {}
    summary.unlink(missing_ok=True)
    if not s or s.get("errors") or len(s.get("seeds_run", [])) != n_seeds:
        return None, f"the shadow harness did not run every seed: {', '.join(s.get('errors') or []) or 'no summary'}"
    if not (build / "dump.vcd").exists():
        return None, "the shadow harness ran but wrote no dump.vcd"
    kept = sh / f"{label}.vcd"
    (build / "dump.vcd").replace(kept)
    (sh / f"{label}_summary.json").write_text(json.dumps(s, indent=1) + "\n")
    return {"name": label, "kind": "shadow", "vcd": str(kept.relative_to(REPO)),
            "verdict": "ran", "seeds": s["seeds_run"], "cycles": n_cycles,
            "profile": str(ppath.relative_to(REPO)), "parameters_asked": profile.get("parameters") or {},
            "secs": round(time.time() - start, 1),
            "command": f"tools/shadow harness, null model, SUITE_VARS=\"SHADOW_UNIT={module} VERILATOR_TRACE=1\""}, ""


def feature_text(f):

    """Purpose: One saturation feature as a few words, for the round table."""
    kind, s, *rest = f
    if kind == "value":
        return f"{s}={rest[0]}"
    if kind in ("rise", "fall"):
        return f"{s}[{rest[0]}] {kind}"
    if kind in ("min", "max"):
        return f"{s} {kind} {rest[0]}"
    if kind == "step":
        return f"{s} {rest[0]}->{rest[1]}"
    if kind == "pair":
        return f"{s}={rest[1]} with {rest[0]}={rest[2]}"
    return " ".join(map(str, f))


def capture(module, shadow=True, seed=1, seeds=None, cycles=None, sat=None):

    """
    Purpose: Capture every trace of the module, round by round until the
             traces stop reaching anything new (the saturation loop in the
             file header), and write the manifest traces.json and the
             quality report quality.json and quality.md. sat holds the
             loop's settings (SATURATION's keys); rounds 1 is a single round,
             the capture without the loop. Returns the manifest.
    """
    sat = dict(SATURATION, **(sat or {}))
    contract_file, contract = contract_of(module)
    out = OUT / module
    out.mkdir(parents=True, exist_ok=True)
    for old in list((out / "shadow").glob("*.vcd")) + list((out / "tb").glob("*.vcd")) + \
            list((out / "system").glob("*.vcd")) if out.exists() else []:
        old.unlink()
    traces, skipped, rounds = [], [], []
    clock, reset = clock_of(contract), reset_of(contract)
    q = None
    start = time.time()

    def keep(rec, rnd, seeds_text, cyc):

        """Purpose: Describe a captured trace, add it, and measure what it reached that no earlier trace had."""
        nonlocal q
        # since: every instance of the module in the VCD is a trace of its own (a testbench that builds the
        # module twice, with other parameters): the first as before, each other named after its instance, with
        # its own scope and its own parameter values
        ports = {p["name"]: p["direction"] for p in contract["ports"]}
        scopes = dut_scopes(V.Vcd(REPO / rec["vcd"]), ports, contract["unit"], rec.get("instances")) \
            if rec["kind"] == "testbench" else []
        recs = [rec] + [dict(rec, name=f"{rec['name']}_{sc.split('.')[-1]}", instance=sc.split(".")[-1])
                        for sc in scopes[1:]]
        if len(recs) > 1:
            rec["instance"] = scopes[0].split(".")[-1]
        total = 0
        for r, sc in zip(recs, scopes or [None]):
            r.update(describe(REPO / r["vcd"], contract, sc))
            traces.append(r)
            if q is None:
                sig = Q.module_signals({"traces": [r], "clock": clock, "reset": reset})
                rtl, pkgs = Q.rtl_texts(REPO, contract["file"])
                q = Q.Quality(module, sig, clock, reset, Q.state_registers(rtl, pkgs, sig), REPO)
            new = q.add(r)
            rounds.append({"round": rnd, "trace": r["name"], "seeds_text": seeds_text, "cycles": cyc,
                           "clocks": q.runs[-1].n, "new": len(new), "total": len(q.feats),
                           "examples": [feature_text(f) for f in sorted(new, key=str)[:4]]})
            print(f"    {r['vcd']} (scope {r['scope']}, {r['secs']} s): {q.runs[-1].n} clocks, "
                  f"{len(new)} new feature(s), {len(q.feats)} in all", flush=True)
            total += len(new)
        return total

    print(f"{module}: capturing the testbench trace ...", flush=True)
    rec, why = tb_trace(module, out, seed)
    if rec is None:
        skipped.append({"trace": "testbench", "why": why})
        print(f"    skipped: {why}", flush=True)
    else:
        keep(rec, 0, str(seed), None)
    tb_more = rec is not None and tb_random(module)
    ppath, profile = RS.profile_of(module)
    n_seeds, base_cycles, first = RS.size(profile or {}, seeds, cycles)
    stopped, quiet, nxt = None, 0, first
    if not shadow:
        skipped.append({"trace": "shadow", "why": "left out (--no-shadow)"})
    for rnd in range(1, sat["rounds"] + 1):
        if not shadow and not tb_more:
            stopped = "no shadow stimulus and a directed testbench: one trace, nothing more to run"
            break
        total = sum(r["clocks"] for r in rounds)
        # since: a cocotb suite's first trace is bounded by its own slice (COCOTB_SUITES), and is not counted
        # against the cap, so that the shadow stimulus and the reruns still get their rounds
        if module in COCOTB:
            total -= sum(r["clocks"] for r in rounds if r["round"] == 0)
        if total >= sat["max_clocks"]:
            stopped = f"the clock cap: {total} clocks captured, max_clocks {sat['max_clocks']}"
            break
        added = 0
        if shadow:
            cyc = min(int(base_cycles * sat["grow"] ** (rnd - 1)), max(base_cycles, sat["max_seed_cycles"]))
            label = "shadow" if rnd == 1 else f"shadow_r{rnd}"
            print(f"{module}: shadow round {rnd}: seeds {nxt}-{nxt + n_seeds - 1}, {cyc} clocks each ...", flush=True)
            rec, why = shadow_trace(module, out, contract_file, contract, n_seeds, cyc, nxt, label)
            if rec is None:
                skipped.append({"trace": label, "why": why})
                print(f"    skipped: {why}", flush=True)
                if rnd == 1:
                    shadow = False
                    if not tb_more:
                        stopped = f"no shadow stimulus ({why}) and a directed testbench: one trace"
                        break
                else:
                    stopped = f"round {rnd} did not run: {why}"
                    break
            else:
                added += keep(rec, rnd, f"{nxt}-{nxt + n_seeds - 1}", cyc)
                nxt += n_seeds
        if tb_more and rnd > 1:
            rec, why = tb_trace(module, out, seed + rnd - 1, f"testbench_s{seed + rnd - 1}")
            if rec is not None:
                added += keep(rec, rnd, str(seed + rnd - 1), None)
        quiet = 0 if added else quiet + 1
        if rnd > 1 and quiet >= sat["patience"]:
            stopped = (f"saturated: {sat['patience']} round(s) in a row added no new feature "
                       f"(stopped after round {rnd})")
            break
    else:
        stopped = f"the round cap: {sat['rounds']} round(s), the last still adding features" if quiet == 0 else \
            f"the round cap: {sat['rounds']} round(s)"
    # since: --in-system - the module's instances in the real system, after the rounds (system_trace())
    if IN_SYSTEM["on"]:
        print(f"{module}: capturing the module in the system (pmic_top's cocotb suite) ...", flush=True)
        rec, why = system_trace(module, out, seed)
        if rec is None:
            skipped.append({"trace": "system", "why": why})
            print(f"    skipped: {why}", flush=True)
        else:
            keep(rec, "system", str(seed), None)
    manifest = {"module": module, "contract": str(contract_file.relative_to(REPO)),
                "commit": subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                                         text=True).stdout.strip(),
                "clock": clock, "reset": reset, "traces": traces, "skipped": skipped}
    if not traces:
        (out / "traces.json").write_text(json.dumps(manifest, indent=1) + "\n")
        sys.exit(f"{module}: no trace captured - nothing to mine")
    secs = round(time.time() - start, 1)
    summary = (f"Stopped: {stopped}. {len(traces)} trace(s), {sum(r['clocks'] for r in rounds)} clocks, "
               f"{len(q.feats)} features, in {secs} s. Stop rule: {sat['patience']} round(s) in a row with no new "
               f"feature; at most {sat['rounds']} shadow round(s) and {sat['max_clocks']} clocks; each round's clocks "
               f"per seed x{sat['grow']} the last, at most {sat['max_seed_cycles']}.")
    saturation = {"settings": sat, "rounds": rounds, "stopped": stopped, "secs": secs, "summary": summary}
    manifest["saturation"] = {"stopped": stopped, "rounds": len(rounds), "secs": secs}
    # since: the slice of a cocotb suite the testbench traces ran, for quality.md and the manifest
    if module in COCOTB:
        saturation["cocotb"] = manifest["cocotb"] = cocotb_slice(module)
    (out / "traces.json").write_text(json.dumps(manifest, indent=1) + "\n")
    res = q.result(saturation)
    (out / "quality.json").write_text(json.dumps(res, indent=1) + "\n")
    (out / "quality.md").write_text(Q.report_md(res))
    print(f"{module}: {summary}", flush=True)
    return manifest


def main():

    """Purpose: The command line in the file header."""
    ap = argparse.ArgumentParser(description="capture a module's passing runs as VCD for the trace miner")
    ap.add_argument("--module", required=True)
    ap.add_argument("--no-shadow", action="store_true", help="the testbench trace only")
    ap.add_argument("--seed", type=int, default=1, help="the testbench's RANDOM_SEED (default 1)")
    ap.add_argument("--seeds", type=int, help="shadow stimulus seeds per round (default: the profile's)")
    ap.add_argument("--cycles", type=int, help="shadow stimulus clocks per seed in the first round (default: the "
                                                "profile's)")
    for k, v in SATURATION.items():
        ap.add_argument("--" + k.replace("_", "-"), type=type(v), default=v)
    ap.add_argument("--no-saturate", action="store_true", help="one round only: the capture without the loop")
    # since: the slice of a cocotb suite (reg_file, spi_slave, pmic_top) - see COCOTB_SUITES
    ap.add_argument("--cocotb-tests", help="the directed tests of the first cocotb trace: a comma-separated list, "
                                           "'default' (the suite's slice) or 'all'")
    ap.add_argument("--cocotb-events", type=int, help="random_walk events in the first cocotb trace (0: none)")
    ap.add_argument("--cocotb-rerun-events", type=int, help="random_walk events in each later round's cocotb "
                                                            "trace (0: no reruns)")
    ap.add_argument("--cocotb-checkers", choices=("all", "top"), help="pmic_top's checker set (CHECKERS): all "
                                                                      "(default) or top, pmic_top_sva alone")
    ap.add_argument("--in-system", action="store_true", help="also trace the module's instances in the real "
                                                              "system: pmic_top's cocotb suite, every checker bound")
    ap.add_argument("--in-system-max", type=int, default=IN_SYSTEM["max"], help="the most instances traced")
    ap.add_argument("--in-system-tests", help="the system run's directed tests (default: its suite's slice)")
    a = ap.parse_args()
    IN_SYSTEM.update(on=a.in_system, max=a.in_system_max, tests=a.in_system_tests)
    COCOTB_SLICE.update(tests=a.cocotb_tests, events=a.cocotb_events, rerun_events=a.cocotb_rerun_events,
                        checkers=a.cocotb_checkers)
    sat = {k: getattr(a, k) for k in SATURATION}
    if a.no_saturate:
        sat["rounds"] = 1
    m = capture(a.module, not a.no_shadow, a.seed, a.seeds, a.cycles, sat)
    print(f"{a.module}: {len(m['traces'])} trace(s); manifest {(OUT / a.module / 'traces.json').relative_to(REPO)}, "
          f"quality report {(OUT / a.module / 'quality.md').relative_to(REPO)}")


if __name__ == "__main__":
    main()
