#!/usr/bin/env python3
#
# Filename:         run_mutation.py
#
# File Description: Mutation testing of the RTL against its own verification.
#                   For each mutant (mutants.py): copy the RTL tree to a
#                   scratch folder, make the one edit there, and run the
#                   mutated module's own testbench - with its bound checker -
#                   through the existing sim/ targets, pointed at the copy by
#                   SV_DIR. The real rtl-systemverilog/ is never written.
#
#                   Each mutant ends as one of:
#                     killed     the testbench or a checker failed
#                     lint       Verilator -Wall refused it - make lint on the
#                                whole design, run first on every mutant, or
#                                the testbench build, which also uses -Wall:
#                                caught before simulation
#                     covers     every check passed, but an SVA cover the
#                                unmutated run hits was not hit: the
#                                regression would read INCONCLUSIVE, not
#                                PASS - caught, but only by a lost cover
#                     timeout    the run did not finish in time (a hang the
#                                watchdog did not end)
#                     survived   everything passed - a gap in the
#                                verification, or a mutant that changes
#                                nothing (an equivalent mutant); telling the
#                                two apart is a judgement this tool does not
#                                make
#                     stillborn  not a legal design (a hard compile error);
#                                left out of the score
#                     ai_equiv   judged equivalent by the triage (--triage)
#                                and not simulated; left out of the score
#                     error      the tool itself failed on this mutant; left
#                                out of the score, to be run again (--ids)
#                   Score = (killed + lint + covers + timeout) / (all -
#                   stillborn - ai_equiv - error).
#
#                   A killed mutant records what killed it: the assertions
#                   that fired, the cocotb tests that failed, the testbench
#                   checks that failed. A run that ended FAIL with none of
#                   those named in its log is listed apart, so that a crash
#                   is never quietly counted as a kill.
#
#                   Built for a run of hours:
#                     - every mutant's outcome is appended to progress.jsonl
#                       as it finishes; --resume DIR continues a run that
#                       was stopped, without repeating what is done
#                     - each simulation runs in its own process group, and
#                       the whole group is killed at the timeout, so a hung
#                       simulator cannot stall the run
#                     - the scratch copies and builds go under SCRATCH,
#                       outside the repository (which may be a slow mount);
#                       only the report and results are written here
#
#                   With --triage FILE (the output of the AI triage task),
#                   a mutant judged "equivalent" with high confidence is not
#                   a test target. --audit says how many of those are
#                   simulated anyway: an equivalent mutant can never be
#                   killed, so every one that is killed is a triage error,
#                   and is reported as one. The default audits all of them.
#
#                   Every mutant is first screened with make lint (a fraction
#                   of a second); only the ones it accepts are simulated.
#                   Every target is first run on the unmutated RTL; a target
#                   that fails there stops the run. A surviving mutant that
#                   hits fewer SVA covers than that run did is marked so.
#
#                   The random tests inside a suite (the host_if suite's
#                   random walk) run with one fixed seed, the same for the
#                   baseline and every mutant, so a mutant's outcome is the
#                   same every time it is run.
#
#                   Usage: run_mutation.py [--modules a,b] [--operators X,Y]
#                                          [--sample N] [--seed S] [--jobs J]
#                                          [--ids ID,ID] [--sim-args "V=1 ..."]
#                                          [--triage FILE] [--audit all|N|0]
#                                          [--list] [--check] [--no-record]
#                                          [--resume DIR] [--two-pass]
#                                          [--slice NAME,NAME] [--first-fail]
#                     --seed      the seed for --sample and for the suites'
#                                 random tests (default 1)
#                     --sim-args  extra make variables for the sim/ target,
#                                 e.g. "HOSTIF_EVENTS=4000" to re-run
#                                 survivors against a longer random walk
#                     --resume    a stopped run's folder (build/mutation/
#                                 <run>): continue it with the same selection
#                     --list      list the mutants and stop (no simulation)
#                     --check     screen every mutant with make lint and stop:
#                                 how many are legal, how many lint catches -
#                                 a health check of the mutant generator
#                     --no-record do not add this run to the module records
#                                 (a trial of the tool, not of the design)
#                     --two-pass  pass 1 runs every mutant on its target's
#                                 fast slice of the suite (slices.py); the
#                                 mutants the slice does not kill - survived,
#                                 timeout, caught only by a lost cover, or
#                                 killed with no failing check named - are
#                                 run again on the whole suite in pass 2 (so
#                                 is a kill by the slice's short random walk
#                                 alone, when it failed after its last event:
#                                 slices.past_cut), and
#                                 only that outcome is kept. A target with no
#                                 slice (a unit testbench) runs whole in pass
#                                 1. Each outcome records the pass that
#                                 decided it ("pass": screen, slice or full)
#                     --slice     the slices to use, by name (default: each
#                                 target's default slice in slices.py)
#                     --baseline-timeout  seconds each unmutated baseline
#                                 run may take (default 3600); a baseline
#                                 that runs longer stops the run as a failed
#                                 baseline. pmic_top's whole tb_top_cocotb
#                                 suite takes 5100-8700 s, so a run that
#                                 needs it sets this higher, e.g. 14400
#                     --first-fail end each run of a cocotb suite at the
#                                 first test that fails: the mutant is
#                                 killed, recorded with that test and the
#                                 assertions that fired before it, not every
#                                 test that would have failed. Baselines and
#                                 the unit testbenches always run whole
#                   Output: verif_automation/build/mutation/<run>/report.txt
#                   and results.json; and every finished run is added to the
#                   record of each module it touched, evidence/mutation/
#                   <module>.json and .md (record.py) - each mutant's outcome
#                   beside its outcomes from earlier runs.
#
# Global variables: REPO, TARGETS, DEFAULT_TARGET, AI_STORE, SCRATCH, RUN,
#                   ACTIVE - see below

import argparse
import concurrent.futures
import datetime
import json
import os
import pathlib
import random
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mutants as M  # noqa: E402
import record as REC  # noqa: E402
import slices as SL  # noqa: E402

# REPO: the repository root
REPO = pathlib.Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                                   cwd=pathlib.Path(__file__).parent).stdout.strip()
                    or pathlib.Path(__file__).resolve().parents[3])
# TARGETS: the sim/ make target that tests each module, and the testbench
#          top whose build folder holds the result, where it is not the
#          module's own unit testbench (tb_<module>, <module>_tb)
TARGETS = {
    "spi_slave": ("tb_host_if", "host_if_tb"),
    "reg_file": ("tb_host_if", "host_if_tb"),
    "pmic_top": ("tb_top", "pmic_top_tb"),
    "pmic_types_pkg": ("tb_top", "pmic_top_tb"),
}
# DEFAULT_TARGET: the unit testbench of a module
DEFAULT_TARGET = ("tb_{m}", "{m}_tb")
# AI_STORE: where the mutants written by the AI step are kept
AI_STORE = REPO / "verif_automation" / "ai" / "mutants"
# SCRATCH: where the scratch RTL copies and their builds go - beside the
#          sim/ builds (TBBUILD, default ~/build/sync_buck), not in the
#          repository: Verilator writes hundreds of small files per build,
#          and the repository may be a Windows mount where each is slow
SCRATCH = pathlib.Path(os.environ.get("TBBUILD") or pathlib.Path.home() / "build" / "sync_buck") / "mutation"
# SIM: the sim/ folder the testbenches run from. The gap-closure step points it at
#      a scratch copy that holds a new checker; otherwise it is the repository's
SIM = pathlib.Path(os.environ.get("SIM_DIR") or REPO / "sim")
# ACTIVE: the simulations running now, so that an interrupt can end them
ACTIVE, ACTIVE_LOCK = set(), threading.Lock()


def target_of(module, mutant=None):
    """
    Purpose: (make target, testbench top) that tests a module - or, given a
             mutant, the one that tests it: a mutant inside pmic_top's
             g_no_telemetry branch exists only in the TELEMETRY_EN=0 build,
             so it is tested by tb_top_notel, the SPI-less run.
    """
    if module in OVERRIDE:
        return OVERRIDE[module]
    if mutant is not None and module == "pmic_top" and in_notel_branch(mutant):
        return "tb_top_notel", "pmic_top_tb"
    t, top = TARGETS.get(module, DEFAULT_TARGET)
    return t.format(m=module), top.format(m=module)


# OVERRIDE: module -> (make target, testbench top) chosen on the command line (--target), to test
#           a module's mutants with a second testbench - e.g. pmic_top with its cocotb suite
OVERRIDE = {}
# EXTRA_TARGETS: the testbenches --target accepts, with the testbench top whose build folder holds the result
EXTRA_TARGETS = {"tb_top_cocotb": "pmic_top_cocotb"}
# COCOTB_DIRS: the folder under tb/ of each cocotb testbench top above
COCOTB_DIRS = {"pmic_top_cocotb": "pmic_top"}
# env CLOSE_TARGET: the same override for the gap-closure step (make close_gaps ... TARGET=tb_top_cocotb)
if os.environ.get("CLOSE_TARGET") in EXTRA_TARGETS:
    OVERRIDE["pmic_top"] = (os.environ["CLOSE_TARGET"], EXTRA_TARGETS[os.environ["CLOSE_TARGET"]])
# FLOWS: the sim/ build folder a target writes to, where it is not "sv"
FLOWS = {"tb_top_notel": "sv_notel"}
# NOTEL_LINES: pmic_top.sv lines of the g_no_telemetry generate branch, read once
NOTEL_LINES = []


def in_notel_branch(m):
    """Purpose: True when the mutant's line is inside pmic_top's `else begin : g_no_telemetry` ... `end`."""
    if not NOTEL_LINES:
        lines = (REPO / "rtl-systemverilog" / "pmic_top.sv").read_text().splitlines()
        start = next((i for i, l in enumerate(lines) if re.search(r"begin\s*:\s*g_no_telemetry", l)), None)
        end = None
        if start is not None:
            end = next((i for i in range(start + 1, len(lines)) if re.match(r"end\b", lines[i])), None)
        NOTEL_LINES.append((start + 1, end + 1) if start is not None and end is not None else (0, -1))
    lo, hi = NOTEL_LINES[0]
    return m.file.endswith("pmic_top.sv") and lo <= m.line <= hi


def mechanical_mutants():
    """Purpose: every mutant the operators make, of every tracked RTL file, in file order."""
    files = subprocess.run(["git", "ls-files", "--", "rtl-systemverilog"], cwd=REPO, capture_output=True,
                           text=True).stdout.split()
    info = M.design_info(REPO / "rtl-systemverilog")
    out = []
    for rel in sorted(f for f in files if f.endswith(".sv")):
        out += M.find(str(REPO / rel), rel, info)
    return out


def all_mutants():

    """
    Purpose: Every mutant: the mechanical ones, and the ones the AI step
             wrote (AI_STORE). An AI-written mutant whose lines have changed
             since it was written cannot be placed; those are counted in
             RUN["stale"] and reported.
    """
    written, RUN["stale"] = M.written(AI_STORE, REPO)
    return sorted(mechanical_mutants() + written, key=lambda m: (m.file, m.start, m.operator, m.id))


def screen(sv_dir):

    """
    Purpose: Run make lint on the RTL tree in sv_dir. Returns (status,
             detail): clean, lint (warnings, named), or stillborn (a hard
             error - not a legal design).
    """
    p = subprocess.run(["make", "-s", "-C", str(REPO / "sim"), "lint", f"SV_DIR={sv_dir}", "COLOR=0"],
                       capture_output=True, text=True, env={**os.environ, "MAKEFLAGS": ""})
    text = p.stdout + p.stderr
    errors = [l for l in text.splitlines() if l.startswith("%Error") and "Exiting due to" not in l]
    warnings = sorted({m.group(1) for m in re.finditer(r"%Warning-(\w+)", text)})
    if errors:
        return "stillborn", re.sub(r"/\S*/rtl-systemverilog/", "", errors[0])[:120]
    if warnings:
        return "lint", "make lint: " + ", ".join(warnings)
    if p.returncode != 0:
        return "stillborn", "make lint failed: " + text.strip()[-100:]
    return "clean", ""


# RUN: per-run settings shared by every worker - the suites' random seed and
#      any extra make variables for the sim/ targets
RUN = {"seed": 1, "sim_args": [], "covers": {}, "stale": [], "stopping": False, "first_fail": False}

# FIRST_FAILED: the line cocotb's regression manager writes when a test fails
FIRST_FAILED = re.compile(r"cocotb\.regression\s+(\w+) failed\b")


def watch_first_fail(proc, log, start, timeout, counts=None):

    """
    Purpose: For --first-fail: wait for a cocotb suite run as proc.wait()
             would, but read its run.log as it grows, and end the run at the
             first test that fails. Returns the log up to and including that
             test's "failed" line - the same text every run, because the
             simulator and cocotb write to the log in the order things
             happen (both line-buffered, see run_target) - or None when the
             run ended by itself. Raises TimeoutExpired at the time limit.
             counts(text, test): whether test's failure, at the end of text,
             ends the run; a failure it turns down (a slice's short walk that
             failed after its last event, slices.past_cut) is passed over and
             the run goes on to the next failing test
    """
    seen, offset, pos = "", 0, 0
    while True:
        try:
            proc.wait(timeout=2)
            return None
        except subprocess.TimeoutExpired:
            if time.time() - start > timeout:
                raise
        if not log.exists():
            continue
        size = log.stat().st_size
        if size < offset:               # the suite's script cleared the log of an earlier run: start again
            seen, offset, pos = "", 0, 0
        with log.open("rb") as f:
            f.seek(offset)
            chunk = f.read()
        offset += len(chunk)
        seen += chunk.decode("utf-8", "replace")
        whole = seen[:seen.rfind("\n") + 1]        # complete lines only
        for hit in FIRST_FAILED.finditer(whole, pos):
            pos = hit.end()
            if counts is None or counts(whole[:hit.end()], hit.group(1)):
                stop(proc)
                return whole[:whole.index("\n", hit.end()) + 1]


def run_target(target, top, sv_dir, build, timeout, extra=(), first_fail=False, cut=None):

    """
    Purpose: Run one sim/ target against the RTL tree in sv_dir, building in
             build. The suite's random seed is fixed (cocotb reads it from
             the environment), so every run of a target draws the same
             random tests. Returns (status, seconds, detail, covers hit -
             None when nothing was simulated).
             extra: more make variables, after --sim-args - a slice's
             TESTCASE and shorter random walk (slices.make_vars)
             first_fail: a cocotb suite only - end the run at the first test
             that fails (watch_first_fail); a killed mutant is then known by
             that test and the assertions that fired before it
             cut: the slice the run uses, if any - a kill's tests that failed
             past the slice's cut (slices.past_cut) are listed apart as
             "past_cut", and a kill by those alone is marked "slice_only"
    """
    build.mkdir(parents=True, exist_ok=True)
    cmd = ["make", "-s", "-C", str(SIM), target, f"SV_DIR={sv_dir}", f"TBBUILD={build}",
           "QUIET=1", "NOFAIL=1", "VJOBS=1", "COLOR=0", *RUN["sim_args"], *extra]
    seed = str(RUN["seed"])
    env = {**os.environ, "MAKEFLAGS": "", "RANDOM_SEED": seed, "COCOTB_RANDOM_SEED": seed}
    first_fail = first_fail and target.endswith(("cocotb", "host_if"))
    if first_fail:
        # line-buffered output from the simulator (stdbuf) and from cocotb's Python, so each line is in
        # run.log as soon as it is written, in the order it was written
        cmd = ["stdbuf", "-oL", "-eL", *cmd]
        env["PYTHONUNBUFFERED"] = "1"
    d = build / FLOWS.get(target, "sv") / top
    early = None
    start = time.time()
    # its own process group: at the timeout make, the simulator and anything
    # else it started are all killed, not only make
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                            env=env)
    with ACTIVE_LOCK:
        ACTIVE.add(proc)
    try:
        if first_fail:
            early = watch_first_fail(proc, d / "run.log", start, timeout,
                                     (lambda text, test: not SL.past_cut(cut, text, test)) if cut else None)
        else:
            proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        stop(proc)
        return "timeout", time.time() - start, f"no result after {timeout:.0f} s", None
    finally:
        with ACTIVE_LOCK:
            ACTIVE.discard(proc)
    if RUN["stopping"]:
        return "error", time.time() - start, "interrupted", None
    secs = time.time() - start
    if early is not None:
        # ended at the first failing test: what killed it, from the log up to that test's end
        failed = FIRST_FAILED.findall(early)
        out = {"assertions": list(dict.fromkeys(re.findall(r"SVA FAIL: (\w+)", early))),
               "tests": failed[-1:], "checks": 0, "watchdog": bool(re.search(r"(?i)watchdog", early)),
               "named": True, "first_fail": True}
        if failed[:-1]:
            out["past_cut"] = failed[:-1]
        return "killed", secs, out, None
    result = d / "result.tsv"
    fields = result.read_text().split("\t") if result.exists() else []
    verdict = fields[2] if len(fields) > 2 else "FAIL"
    covers = int(fields[4]) if len(fields) > 4 and fields[4].isdigit() else None
    simulated = (d / "results.xml").exists() if target.endswith(("cocotb", "host_if")) else (d / "run.log").exists()
    if not simulated:
        log = d / "build.log" if (d / "build.log").exists() else d / "run.log"
        text = log.read_text(errors="replace") if log.exists() else ""
        errors = [l for l in text.splitlines() if l.startswith("%Error") and "Exiting due to" not in l]
        warnings = sorted({m.group(1) for m in re.finditer(r"%Warning-(\w+)", text)})
        if warnings and not errors:
            return "lint", secs, "Verilator: " + ", ".join(warnings), None
        return "stillborn", secs, (errors[0][:120] if errors else "build failed"), None
    if verdict == "FAIL":
        k = killed_by(d)
        if cut and k["tests"]:
            log = (d / "run.log").read_text(errors="replace") if (d / "run.log").exists() else ""
            past = [t for t in k["tests"] if SL.past_cut(cut, log, t)]
            if past:
                k["past_cut"] = past
                k["slice_only"] = len(past) == len(k["tests"])
        return "killed", secs, k, covers
    return "survived", secs, "", covers


def stop(proc):
    """Purpose: end a simulation and everything it started."""
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    proc.wait()


def killed_by(d):

    """
    Purpose: What failed in the run whose build folder is d, read from its
             log and its cocotb results: the bound assertions that fired,
             the cocotb tests that failed, the testbench checks that failed.
             Returns a dict with those and "named" - False when the run
             ended FAIL with none of them in its log, which needs a look.
    """
    log = (d / "run.log").read_text(errors="replace") if (d / "run.log").exists() else ""
    assertions = list(dict.fromkeys(re.findall(r"SVA FAIL: (\w+)", log)))
    # testbench checks: "[t] FAIL  label" (pmic_top_tb.v) or "[t] CHECK FAIL: label" (the SV unit benches)
    checks = re.findall(r"(?m)^\[[^\]]*\]\s+(?:CHECK\s+)?FAIL:?\s+(.*)$", log)
    tests = []
    if (d / "results.xml").exists():
        try:
            for case in xml.etree.ElementTree.parse(d / "results.xml").getroot().iter("testcase"):
                if case.find("failure") is not None or case.find("error") is not None:
                    tests.append(case.get("name", "?"))
        except xml.etree.ElementTree.ParseError:
            pass
    watchdog = bool(re.search(r"(?i)watchdog", log))
    out = {"assertions": assertions, "tests": tests, "checks": len(checks), "watchdog": watchdog,
           "named": bool(assertions or tests or checks or watchdog)}
    if checks:
        out["first_check"] = " ".join(checks[0].split())[:100]
    if not out["named"]:
        tail = [line.strip() for line in log.splitlines() if line.strip()]
        out["log_end"] = tail[-1][:160] if tail else "the log is empty"
    return out


def killed_text(k):
    """Purpose: one line saying what killed a mutant, from killed_by()'s dict."""
    parts = []
    if k["assertions"]:
        parts.append(f"assertion {k['assertions'][0]}" + (f" +{len(k['assertions']) - 1}" if len(k["assertions"]) > 1 else ""))
    if k["tests"]:
        parts.append(f"test {k['tests'][0]}" + (f" +{len(k['tests']) - 1}" if len(k["tests"]) > 1 else ""))
    if k["checks"]:
        parts.append(f"{k['checks']} testbench check{'s' if k['checks'] > 1 else ''}")
    if k["watchdog"] and not parts:
        parts.append("the testbench watchdog")
    return ", ".join(parts) if parts else f"NO FAILING CHECK NAMED - log ends: {k.get('log_end', '')}"


def run_one(m, work, timeout, keep, simulate=True, slice_name=None, two_pass=False):

    """
    Purpose: Make one mutant in a scratch copy of the RTL, screen it with
             make lint, and - if lint accepts it and simulate is set - test
             it. Returns (status, seconds, detail, extra); extra holds
             "killed_by" for a killed mutant.
             slice_name: run the target's fast slice (slices.py), not the
             whole suite. two_pass: say in extra["pass"] what decided the
             outcome - screen (make lint, before any simulation), slice or
             full (the whole suite)
    """
    root = work / m.id
    extra = {}
    try:
        shutil.rmtree(root, ignore_errors=True)
        tree = root / "rtl-systemverilog"
        shutil.copytree(REPO / "rtl-systemverilog", tree)
        path = REPO / m.file
        raw = path.read_bytes().decode("utf-8", "replace")
        text = m.apply(raw.replace("\r", ""))
        (tree / pathlib.Path(m.file).relative_to("rtl-systemverilog")).write_bytes(
            (text.replace("\n", "\r\n") if "\r\n" in raw else text).encode())
        start = time.time()
        status, detail = screen(tree)
        secs = time.time() - start
        if two_pass:
            extra["pass"] = "screen"
        if status == "clean" and simulate:
            target, top = target_of(m.unit, m)
            status, secs, detail, covers = run_target(target, top, tree, root / "build", timeout,
                                                      SL.make_vars(slice_name) if slice_name else (),
                                                      RUN["first_fail"], slice_name)
            if two_pass:
                extra["pass"] = "slice" if slice_name else "full"
            # the covers to compare with: the unmutated run of the same target and slice
            base = RUN["covers"].get((target, slice_name))
            if status == "killed":
                extra["killed_by"] = detail
                detail = killed_text(detail)
            if status == "survived" and covers is not None and base is not None and covers < base:
                status, detail = "covers", f"hit {covers} SVA covers, the unmutated run {base}"
    except Exception as e:          # the tool failed, not the mutant: reported, never scored
        status, secs, detail = "error", 0.0, f"{type(e).__name__}: {e}"[:200]
    if not keep:
        shutil.rmtree(root, ignore_errors=True)
    return status, secs, detail, extra


def repeats(ms):

    """
    Purpose: For --check: the mutants that are not a mutant of their own -
             each (id, what) where what is "changes no code" or "the same
             code as <id>". Compared with comments and spacing taken out.
    """
    out, by_file = [], {}
    for m in ms:
        by_file.setdefault(m.file, []).append(m)
    for file, group in by_file.items():
        text = M.source_text(str(REPO / file))
        seen = {M.code_key(text): None}
        for m in group:
            key = M.code_key(m.apply(text))
            if key in seen:
                out.append((m.id, "changes no code" if seen[key] is None else f"the same code as {seen[key]}"))
            else:
                seen[key] = m.id
    return out


def describe(ms):

    """
    Purpose: Mutants as the dicts the module records keep: id, where it is,
             the operator, the description, and the line before and after.
    """
    out = []
    for m in ms:
        before, after = line_pair(m)
        out.append({"id": m.id, "file": m.file, "unit": m.unit, "line": m.line, "operator": m.operator,
                    "description": m.description, "before": before, "after": after})
    return out


def line_pair(m):

    """
    Purpose: The mutated line before and after the edit. For an edit of
             several lines (an AI-written mutant), every line it replaces
             and every line it puts there, joined with " / ".
    """
    text = M.source_text(str(REPO / m.file))
    if m.operator != M.AI_OPERATOR:
        return text.split("\n")[m.line - 1].strip(), m.apply(text).split("\n")[m.line - 1].strip()
    old, new = text[m.start:m.end].split("\n"), m.new_text.split("\n")
    while len(old) > 1 and len(new) > 1 and old[0].strip() == new[0].strip():
        old, new = old[1:], new[1:]
    while len(old) > 1 and len(new) > 1 and old[-1].strip() == new[-1].strip():
        old, new = old[:-1], new[:-1]
    return " / ".join(x.strip() for x in old), " / ".join(x.strip() for x in new)


def report(results, header):

    """
    Purpose: The text report: header, per-module and per-operator tables,
             and every survivor with its line before and after.
    """
    out = header + [""]
    cols = ["killed", "lint", "covers", "timeout", "survived", "stillborn"]
    for extra in ("ai_equiv", "error"):
        if any(r["status"] == extra for r in results):
            cols.append(extra)
    if any(r["status"] == "clean" for r in results):
        cols = ["clean", "lint", "stillborn"]          # a --check run: nothing simulated

    def table(key, title):
        rows = {}
        for r in results:
            rows.setdefault(r[key], {c: 0 for c in cols})[r["status"]] += 1
        out.append(f"{title:<16}{'mutants':>8}" + "".join(f"{c:>11}" for c in cols) + f"{'score':>8}")
        tot = {c: 0 for c in cols}
        for name in sorted(rows):
            row = rows[name]
            for c in cols:
                tot[c] += row[c]
            out.append(_row(name, row, cols))
        out.append(_row("TOTAL", tot, cols))
        out.append("")
    table("unit", "module")
    table("operator", "operator")
    surv = [r for r in results if r["status"] == "survived"]
    if "survived" in cols:
        out.append(f"SURVIVORS ({len(surv)})")
        out.append("")
    for r in surv:
        out.append(f"  {r['id']}  {r['file']}:{r['line']}  {r['operator']}  {r['description']}"
                   + (f"  [{r['detail']}]" if r["detail"] else ""))
        out.append(f"      before: {r['before']}")
        out.append(f"      after:  {r['after']}")
        if r.get("triage"):
            t = r["triage"]
            out.append(f"      triage: {t['verdict']} ({t['confidence']}) - {t['reason']}")
    judged = [r for r in results if r.get("triage")]
    if judged:
        eq = [r for r in judged if r["triage"]["verdict"] == "equivalent" and r["triage"]["confidence"] == "high"]
        audited = [r for r in eq if r["status"] != "ai_equiv"]
        wrong = [r for r in audited if r["status"] in ("killed", "covers", "timeout")]
        out += ["", "AI TRIAGE", "",
                f"  judged: {len(judged)}   plausible: {len(judged) - len(eq)}   equivalent (high confidence): {len(eq)}",
                f"  audited by simulation: {len(audited)} of {len(eq)}   contradicted (judged equivalent, but "
                f"killed): {len(wrong)}", ""]
        for r in wrong:
            out.append(f"  TRIAGE ERROR  {r['id']}  {r['file']}:{r['line']}  {r['operator']}  {r['description']}")
            out.append(f"      the triage said: {r['triage']['reason']}")
    weak = [r for r in results if r["status"] == "covers"]
    if weak:
        out += ["", f"CAUGHT ONLY BY A LOST COVER ({len(weak)}) - no check failed", ""]
        for r in weak:
            out.append(f"  {r['id']}  {r['file']}:{r['line']}  {r['operator']}  {r['description']}  [{r['detail']}]")
            out.append(f"      before: {r['before']}")
            out.append(f"      after:  {r['after']}")
    other = [r for r in results if r["status"] in ("stillborn", "timeout")]
    if other:
        out += ["", f"STILLBORN AND TIMEOUT ({len(other)})", ""]
        out += [f"  {r['id']}  {r['status']}  {r['detail']}" for r in other]
    killed = [r for r in results if r["status"] == "killed" and r.get("killed_by")]
    if killed:
        by = [r["killed_by"] for r in killed]
        unnamed = [r for r in killed if not r["killed_by"]["named"]]
        out += ["", f"WHAT KILLED THEM ({len(killed)})", "",
                f"  a bound assertion fired:                      {sum(bool(k['assertions']) for k in by)}",
                f"  no assertion, a test or testbench check did:  "
                f"{sum(not k['assertions'] and bool(k['tests'] or k['checks']) for k in by)}",
                f"  only the testbench watchdog:                  "
                f"{sum(not (k['assertions'] or k['tests'] or k['checks']) and k['watchdog'] for k in by)}",
                f"  nothing named in the log:                     {len(unnamed)}"]
        if unnamed:
            out += ["", f"KILLED WITH NO FAILING CHECK NAMED ({len(unnamed)}) - check each is a real failure, not a "
                        "crash of the run; run again with IDS= and --keep to see the log", ""]
            out += [f"  {r['id']}  {r['description']}  [{r['detail']}]" for r in unnamed]
    errors = [r for r in results if r["status"] == "error"]
    if errors:
        out += ["", f"ERRORS ({len(errors)}) - the tool failed on these; they are not scored. Run them again "
                    "with IDS=", ""]
        out += [f"  {r['id']}  {r['detail']}" for r in errors]
    return "\n".join(out) + "\n"


def _row(name, row, cols):
    """Purpose: one table row with the score."""
    n = sum(row.values())
    live = n - row["stillborn"] - row.get("ai_equiv", 0) - row.get("error", 0)
    if "clean" in cols:
        score = "-"
    else:
        score = f"{100 * (row['killed'] + row['lint'] + row['covers'] + row['timeout']) / live:.1f}%" if live else "-"
    return f"{name:<16}{n:>8}" + "".join(f"{row[c]:>11}" for c in cols) + f"{score:>8}"


def main():

    """
    Purpose: Select the mutants, check every target passes unmutated, run the
             mutants in parallel, and write the report and results.
    """
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modules")
    ap.add_argument("--operators")
    ap.add_argument("--ids")
    ap.add_argument("--sample", type=int)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--sim-args", default="")
    ap.add_argument("--triage")
    ap.add_argument("--audit", default="all")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--timeout-factor", type=float, default=10.0)
    ap.add_argument("--baseline-timeout", type=float, default=3600.0,
                    help="seconds each unmutated baseline run may take before the run stops (default 3600); "
                         "pmic_top's whole tb_top_cocotb suite runs past an hour")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--keep", action="store_true", help="keep each mutant's scratch folder")
    ap.add_argument("--no-record", action="store_true")
    ap.add_argument("--target", choices=sorted(EXTRA_TARGETS),
                    help="test the selected module's mutants with this testbench instead of its usual one")
    ap.add_argument("--resume")
    ap.add_argument("--two-pass", action="store_true",
                    help="pass 1 on each target's fast slice (slices.py), pass 2 on the whole suite for what it "
                         "did not kill")
    ap.add_argument("--slice", help="the slices for --two-pass, by name (default: each target's default)")
    ap.add_argument("--first-fail", action="store_true",
                    help="end each cocotb suite run at its first failing test (the mutant is killed)")
    args = ap.parse_args()
    if args.target:
        if not args.modules or "," in args.modules:
            sys.exit("--target needs exactly one --modules")
        OVERRIDE[args.modules] = (args.target, EXTRA_TARGETS[args.target])

    # --resume: the stopped run's own selection, whatever is given now
    selection = ("modules", "operators", "ids", "sample", "seed", "sim_args", "triage", "audit", "check",
                 "two_pass", "slice", "first_fail")
    done_before, meta, pending_before = {}, {}, {}
    out = pathlib.Path(args.resume).resolve() if args.resume else \
        REPO / "verif_automation" / "build" / "mutation" / datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    if args.resume:
        if not (out / "progress.jsonl").exists():
            sys.exit(f"{out} has no progress.jsonl - not a run that can be continued")
        lines = [json.loads(x) for x in (out / "progress.jsonl").read_text().splitlines() if x.strip()]
        # a two-pass run also holds provisional lines: pass 1's outcome of a mutant still to be run in pass 2
        meta, done_before = lines[0], {r["id"]: r for r in lines[1:] if not r.get("provisional")}
        pending_before = {r["id"]: r for r in lines[1:] if r.get("provisional")}
        for k in selection:
            # a run started before an option existed did not use it: its default
            setattr(args, k, meta["selection"].get(k, ap.get_default(k)))

    RUN["seed"] = args.seed
    RUN["sim_args"] = args.sim_args.split()
    RUN["first_fail"] = args.first_fail
    # --two-pass: the slice each target is run on in pass 1, checked against its suite
    slices = {}
    if args.two_pass and not args.check:
        if any(a.startswith("TESTCASE=") for a in RUN["sim_args"]):
            sys.exit("--two-pass chooses the tests of pass 1 itself - leave TESTCASE out of --sim-args")
        slices = dict(SL.DEFAULT)
        for name in (args.slice.split(",") if args.slice else []):
            SL.check(name)
            slices[SL.SLICES[name]["target"]] = name
        for name in slices.values():
            SL.check(name)
    ms = every = all_mutants()
    total_found = len(ms)
    if args.modules:
        want = set(args.modules.split(","))
        ms = [m for m in ms if m.unit in want]
    if args.operators:
        want = set(args.operators.split(","))
        ms = [m for m in ms if m.operator in want]
    if args.ids:
        want = set(args.ids.split(","))
        ms = [m for m in ms if m.id in want]
    if args.sample and args.sample < len(ms):
        ms = sorted(random.Random(args.seed).sample(ms, args.sample), key=lambda m: (m.file, m.start))
    if slices:
        # only the slices of the targets this run uses; a continued run must use the very same slices
        used = {target_of(m.unit, m)[0] for m in ms}
        slices = {t: name for t, name in slices.items() if t in used}
        digests = {name: SL.digest(name) for name in sorted(slices.values())}
        if args.resume and meta.get("slices", digests) != digests:
            sys.exit(f"that run used the slices {meta.get('slices')}; they are now {digests} - start a new run")
    # triage: which mutants were judged equivalent, and which of those to audit
    triage, skip = {}, set()
    if args.triage:
        triage = json.loads(pathlib.Path(args.triage).read_text())["verdicts"]
        eq = [m.id for m in ms if triage.get(m.id, {}).get("verdict") == "equivalent"
              and triage[m.id].get("confidence") == "high"]
        if args.audit != "all":
            keep = set(random.Random(args.seed).sample(eq, min(int(args.audit), len(eq))))
            skip = set(eq) - keep
    if args.list:
        for m in ms:
            print(f"{m.id:36s} {m.file}:{m.line:<5d} {m.operator}  {m.description}")
        print(f"{len(ms)} mutants listed (the whole design has {total_found})")
        if RUN["stale"]:
            print(f"{len(RUN['stale'])} AI-written mutants no longer match the RTL and are left out: "
                  + ", ".join(RUN["stale"]))
        return

    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                            text=True).stdout.strip() or "unknown"
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "rtl-systemverilog", "sva", "tb"], cwd=REPO,
                           capture_output=True, text=True).stdout.strip()
    if args.resume:
        if meta["commit"] != commit or meta["dirty"] != bool(dirty):
            sys.exit(f"that run was of commit {meta['commit']}{' with uncommitted changes' if meta['dirty'] else ''}; "
                     f"the tree is now {commit}{' with uncommitted changes' if dirty else ''} - start a new run")
        # an outcome is kept only if the mutant is still the same edit; an error is run again
        kept = {m.id: done_before[m.id] for m in ms if m.id in done_before
                and done_before[m.id]["description"] == m.description and done_before[m.id]["status"] != "error"}
        # pending: pass 1 done, the slice did not kill it, pass 2 still to run (or it failed with an error)
        pending = {m.id: pending_before[m.id] for m in ms if m.id in pending_before and m.id not in kept
                   and pending_before[m.id]["description"] == m.description}
    else:
        out.mkdir(parents=True, exist_ok=True)
        kept, pending = {}, {}
        (out / "progress.jsonl").write_text(json.dumps({
            "commit": commit, "dirty": bool(dirty), "selection": {k: getattr(args, k) for k in selection},
            **({"slices": {name: SL.digest(name) for name in sorted(slices.values())}} if slices else {})}) + "\n")
    scratch = SCRATCH / out.name
    work = scratch / "work"
    work.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(work).free / 1e9
    if free < 1.0 + 0.3 * args.jobs:
        print(f"warning: {free:.1f} GB free under {SCRATCH} - each running mutant needs up to 0.2 GB", flush=True)

    # baseline: make lint, and every target used, must pass on the unmutated RTL
    status, detail = screen(REPO / "rtl-systemverilog")
    if status != "clean":
        sys.exit(f"baseline: make lint does not pass on the unmutated RTL ({detail}) - fix that first")
    # baseline: "<target>" or "<target>, slice <name>" -> seconds, as the report and the records show it;
    # base_secs: the same by (target, slice or None), for the time limits
    baseline, base_secs = {}, {}

    def run_baselines(wanted):
        """Purpose: run each (target, top, slice) not run yet on the unmutated RTL; any failure stops the run."""
        for target, top, sl in sorted(wanted, key=lambda w: (w[0], w[2] or "")):
            if (target, sl) in base_secs:
                continue
            label = target + (f", slice {sl}" if sl else "")
            print(f"baseline  {label} ...", flush=True)
            status, secs, detail, covers = run_target(target, top, REPO / "rtl-systemverilog",
                                                      scratch / "baseline" / (target + (f"_{sl}" if sl else "")),
                                                      args.baseline_timeout, SL.make_vars(sl) if sl else ())
            if status != "survived":
                why = killed_text(detail) if status == "killed" else detail
                sys.exit(f"baseline: {label} fails on the unmutated RTL ({status}: {why}) - fix that first")
            baseline[label], base_secs[(target, sl)] = secs, secs
            RUN["covers"][(target, sl)] = covers

    def slice_of(m):
        """Purpose: the slice a mutant runs on in pass 1 - None in a one-pass run, or where its target has none."""
        return slices.get(target_of(m.unit, m)[0])

    def limit(m, sl):
        """Purpose: a mutant's time limit - the factor times the unmutated run of the same target and slice."""
        return max(120.0, args.timeout_factor * base_secs.get((target_of(m.unit, m)[0], sl), 0))

    todo = [m for m in ms if m.id not in kept and m.id not in pending]
    if args.check:
        pass
    elif slices:
        run_baselines({(*target_of(m.unit, m), slice_of(m)) for m in todo})
    else:
        run_baselines({(*target_of(m.unit, m), None) for m in ms})
    print(f"running {len(todo)} mutants on {args.jobs} jobs"
          + (" - pass 1, on the fast slices" if slices else "")
          + (f" ({len(kept) + len(pending)} already done in {out.name})" if kept or pending else ""), flush=True)

    # an interrupt, a kill or a closed terminal all stop the run the same clean way
    def interrupted(signum, frame):
        raise KeyboardInterrupt
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, interrupted)

    results, done = list(kept.values()), len(kept) + len(pending)
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs)

    def run_pass(batch, sl_of, progress, second):
        """
        Purpose: Run a batch of mutants, each on sl_of(m) (a slice, or None
                 for the whole suite), and write each outcome to progress as
                 it finishes. In pass 1 of a two-pass run, an outcome the
                 slice cannot decide is written as provisional and kept in
                 pending for pass 2; in pass 2 the outcome is the result.
        """
        nonlocal done
        futures = {pool.submit(run_one, m, work, limit(m, sl_of(m)), args.keep,
                               not args.check and m.id not in skip, sl_of(m), bool(slices)): m
                   for m in batch}
        started, told, count = time.time(), time.time(), 0
        for fut in concurrent.futures.as_completed(futures):
            m = futures[fut]
            status, secs, detail, extra = fut.result()
            if status == "clean" and m.id in skip:
                status, detail = "ai_equiv", "judged equivalent by the triage; not simulated"
            before, after = line_pair(m)
            r = {"id": m.id, "file": m.file, "unit": m.unit, "line": m.line, "operator": m.operator,
                 "description": m.description, "status": status, "detail": detail,
                 "seconds": round(secs, 1), "before": before, "after": after, **extra}
            if m.id in triage:
                r["triage"] = triage[m.id]
            if second:
                # what the slice said, beside what the whole suite decided
                r["slice_status"] = pending[m.id]["status"]
            elif sl_of(m) and (status in ("survived", "covers", "timeout")
                               or (status == "killed" and (not extra["killed_by"]["named"]
                                                           or extra["killed_by"].get("slice_only")))):
                # the slice cannot decide it: provisional, run on the whole suite in pass 2 - a kill by the
                # short walk's closing checks alone (slices.past_cut) is not known to be the whole suite's
                r["provisional"] = True
                pending[m.id] = r
            if not r.get("provisional"):
                results.append(r)
            progress.write(json.dumps(r) + "\n")
            progress.flush()
            count += 1
            if not second:
                done += 1
            if not args.check or status != "clean":
                where = f"[pass 2: {count}/{len(batch)}]" if second else f"[{done}/{len(ms)}]"
                print(f"{where} {status:9s} {m.id}  {m.description}"
                      + (f"  [{detail}]" if detail and status in ("lint", "stillborn", "killed", "error") else "")
                      + ("  - to the whole suite in pass 2" if r.get("provisional") else ""), flush=True)
            if time.time() - told > 300 and count < len(batch):
                told, gone = time.time(), time.time() - started
                left = gone / count * (len(batch) - count)
                print(f"    {gone / 60:.0f} min so far in this pass, about {left / 60:.0f} min left in it",
                      flush=True)

    second = []
    try:
        with (out / "progress.jsonl").open("a") as progress:
            run_pass(todo, slice_of if slices else (lambda m: None), progress, False)
            # pass 2: every mutant the slice did not kill, on the whole suite; only this outcome is kept
            second = sorted((m for m in ms if m.id in pending), key=lambda m: (m.file, m.start, m.id))
            if second:
                run_baselines({(*target_of(m.unit, m), None) for m in second})
                print(f"pass 2: running the {len(second)} mutants the slices did not kill on the whole suite",
                      flush=True)
                run_pass(second, lambda m: None, progress, True)
    except KeyboardInterrupt:
        # stop cleanly: nothing new starts, running simulations are ended, what is done is kept
        RUN["stopping"] = True
        pool.shutdown(wait=False, cancel_futures=True)
        with ACTIVE_LOCK:
            running = list(ACTIVE)
        for proc in running:
            stop(proc)
        pool.shutdown(wait=True)
        shutil.rmtree(scratch, ignore_errors=True)
        sys.exit(f"\nstopped after {done} of {len(ms)} mutants"
                 + (f" ({len(pending) - sum(r['id'] in pending for r in results)} still to run in pass 2)"
                    if slices else "") + f". Continue with:  make mutate RESUME={out}")
    pool.shutdown(wait=True)
    results.sort(key=lambda r: (r["file"], r["line"], r["id"]))
    if not args.keep:
        shutil.rmtree(scratch, ignore_errors=True)

    # two_pass_text: what the two passes ran and what each decided, for the report and the records
    two_pass_text = ""
    if slices:
        by = {k: sum(r.get("pass") == k for r in results) for k in ("screen", "slice", "full")}
        two_pass_text = (f"two-pass: pass 1 ran every mutant on the fast slice {'; '.join(SL.describe(n) for n in sorted(set(slices.values())))}"
                         f"; the {sum(bool(r.get('slice_status')) for r in results)} it did not kill (survived, "
                         "timeout, lost cover, killed with no failing check named, or killed only by the short walk "
                         "after its last event) were run on the whole suite in "
                         f"pass 2, and only that outcome is kept. Decided by the lint screen: {by['screen']}, on the "
                         f"slice: {by['slice']}, on the whole suite: {by['full']}")
    scope = (f"{len(ms)} mutants" + (f" (a sample of the design's {total_found}, seed {args.seed})" if args.sample
                                     else f" (the whole design has {total_found})"))
    header = [f"mutation report - {datetime.date.today().isoformat()} - commit {commit}"
              + (" (uncommitted changes in rtl / sva / tb)" if dirty else ""),
              f"scope: {scope}; modules: {args.modules or 'all'}; operators: {args.operators or 'all'}",
              ("tests: " + args.modules + " mutants run with " + args.target + " (the module's cocotb suite with its "
               "bound checker), not its usual testbench" if args.target else
               "tests: each module's own testbench with its bound checker (reg_file and spi_slave: the host_if "
               "cocotb suite; pmic_top: the integration testbench)"),
              "baseline: make lint passes" + "".join(f", {t} passes ({s:.0f} s)" for t, s in sorted(baseline.items())),
              f"random tests: seed {args.seed}" + (f"; extra sim settings: {args.sim_args}" if args.sim_args else ""),
              *([f"triage: {args.triage}; audit of the mutants it judged equivalent: {args.audit}"]
                if args.triage else []),
              *([two_pass_text] if two_pass_text else []),
              *(["first fail: each run of a cocotb suite was ended at its first failing test, so a kill there "
                 "names that test and the assertions that fired before it"] if args.first_fail else []),
              "score = (killed + lint + covers + timeout) / (mutants - stillborn - ai_equiv - error); a survivor "
              "is a gap or an equivalent mutant"]
    if args.check:
        same = repeats(ms)
        header[2:] = ["check only: every mutant screened with make lint, none simulated",
                      "clean = legal and accepted by lint (would be simulated); lint = caught by make lint; "
                      "stillborn = not legal code (a fault in the mutant generator if it is not 0)",
                      f"repeats: {len(same)} mutants change no code or are the same code as another (should be 0)"
                      + "".join(f"\n  {mid}: {what}" for mid, what in same)]
    if RUN["stale"]:
        header.append(f"left out: {len(RUN['stale'])} AI-written mutants whose lines have changed since they "
                      f"were written ({', '.join(RUN['stale'])})")
    text = report(results, header)
    (out / "report.txt").write_text(text)
    (out / "results.json").write_text(json.dumps({"header": header, "results": results}, indent=1) + "\n")
    print(text)
    print(f"report: {out / 'report.txt'}")
    if not args.no_record and not args.check:
        # the module records: this run added to the history of every module it touched
        narrowed = [f"{k} {v}" for k, v in (("operators", args.operators), ("ids", args.ids), ("sample", args.sample),
                                           ("triage audit", args.audit if args.triage else None)) if v]
        units = {r["unit"] for r in results}
        paths = REC.add_mutation(results, describe([m for m in every if m.unit in units]),
                                 ", ".join(narrowed) or None, baseline, args.seed, RUN["sim_args"],
                                 two_pass_text or None, args.first_fail)
        print("recorded in: " + ", ".join(str(p) for p in paths))

if __name__ == "__main__":
    main()
