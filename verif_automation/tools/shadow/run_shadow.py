#!/usr/bin/env python3
#
# Filename:         run_shadow.py
#
# File Description: Builds and runs the differential harness for one unit
#                   (shadow_harness.py) and turns what it wrote into a
#                   readable divergences report. The build goes through the
#                   repository's own cocotb runner, sim/scripts/run_cocotb.sh,
#                   with this folder's Makefile as the suite and the whole RTL
#                   as the sources, into a build directory the caller names
#                   (under verif_automation/build/). No AI is involved: the
#                   ai/ task shadow_model calls run() between the agent's
#                   turns, and a designer can run a hand-written model the
#                   same way:
#
#                   Usage: run_shadow.py --unit pgood_gen --model m.py --out DIR
#                                        [--seeds N] [--cycles N] [--first-seed N]
#                                        [--profile FILE]
#                          run_shadow.py --unit pgood_gen --out DIR --probe
#
#                   The contract comes from make contract
#                   (verif_automation/build/contract/<unit>.json); the stimulus
#                   profile from profiles/<unit>.json when it exists.
#
# Global variables: HERE, REPO, CONTRACT, PROFILES, RUNNER, VFLAGS,
#                   RUN_TIMEOUT - see below

import argparse
import json
import os
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stimulus  # noqa: E402

# REPO: the repository root
REPO = HERE.parents[2]
# CONTRACT: where make contract writes the contracts
CONTRACT = REPO / "verif_automation" / "build" / "contract"
# PROFILES: the designer's stimulus profiles, one per unit
PROFILES = HERE / "profiles"
# RUNNER: the repository's cocotb runner
RUNNER = REPO / "sim" / "scripts" / "run_cocotb.sh"
# VFLAGS: Verilator flags - the cocotb suites' lint level and waivers; a
#         warning does not stop the build, since this is a comparison and the
#         lint has its own gate
VFLAGS = "--assert -Wall -Wno-WIDTHEXPAND -Wno-UNUSEDPARAM -Wno-SYNCASYNCNET -Wno-fatal"
# RUN_TIMEOUT: seconds one harness run may take
RUN_TIMEOUT = 3600


def rtl_sources():

    """Purpose: The RTL as the suites compile it: the package first, then every other .sv file."""
    sv = REPO / "rtl-systemverilog"
    pkg = sv / "pkg" / "pmic_types_pkg.sv"
    rest = sorted(p for p in list(sv.glob("*.sv")) + list(sv.glob("*/*.sv")) if p != pkg)
    return [str(pkg)] + [str(p) for p in rest]


def profile_of(unit, path=None):

    """Purpose: (the profile's path or None, the profile as a dict)."""
    p = pathlib.Path(path) if path else PROFILES / f"{unit}.json"
    return (p if p.is_file() else None), stimulus.load_profile(p)


def size(profile, seeds=None, cycles=None, first=None):

    """Purpose: The run's (seeds, cycles, first seed): the command line, else the profile, else the defaults."""
    return (int(seeds or profile.get("seeds") or stimulus.DEFAULT_SEEDS),
            int(cycles or profile.get("cycles") or stimulus.DEFAULT_CYCLES),
            int(first or profile.get("first_seed") or 1))


def run(unit, out, model=None, seeds=None, cycles=None, first=None, profile_path=None):

    """
    Purpose: One harness run into out/ (out/sim is the build directory).
             With no model it only probes the interface. Returns a dict:
             ok (the test ran to the end), secs, interface, summary (None
             when probing), the size asked for, and the log's tail when it
             did not run to the end.
    """
    out = pathlib.Path(out).resolve()
    contract = CONTRACT / f"{unit}.json"
    if not contract.exists():
        raise SystemExit(f"{unit}: no contract in {contract.relative_to(REPO)} - run make contract first")
    ppath, profile = profile_of(unit, profile_path)
    stimulus.clock_and_reset(json.loads(contract.read_text()), profile)     # refuses a unit with no clock
    n_seeds, n_cycles, first_seed = size(profile, seeds, cycles, first)
    flags = VFLAGS + "".join(f" -G{k}={int(v)}" for k, v in (profile.get("parameters") or {}).items())
    build = out / "sim"
    for f in ("interface.json", "shadow_summary.json", "divergences.json"):
        (out / f).unlink(missing_ok=True)
    env = dict(os.environ, SHADOW_CONTRACT=str(contract), SHADOW_PROFILE=str(ppath or ""),
               SHADOW_MODEL=str(model or ""), SHADOW_OUT=str(out), SHADOW_SEEDS=str(n_seeds),
               SHADOW_CYCLES=str(n_cycles), SHADOW_FIRST_SEED=str(first_seed), SUITE_VARS=f"SHADOW_UNIT={unit}",
               QUIET="1", NOFAIL="1", PYTHONDONTWRITEBYTECODE="1")
    start = time.time()
    cmd = ["bash", str(RUNNER), str(build), "shadow", f"{unit}_shadow", str(HERE), flags, *rtl_sources()]
    try:
        subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=RUN_TIMEOUT, cwd=REPO / "sim")
    except subprocess.TimeoutExpired:
        pass
    secs = round(time.time() - start, 1)
    xml = build / "results.xml"
    ok = xml.exists() and "<testcase" in xml.read_text() and "<failure" not in xml.read_text() \
        and "<error" not in xml.read_text()
    res = {"ok": ok, "secs": secs, "seeds": n_seeds, "cycles": n_cycles, "first_seed": first_seed,
           "profile": str(ppath.relative_to(REPO)) if ppath else None,
           "interface": json.loads((out / "interface.json").read_text()) if (out / "interface.json").exists()
           else None,
           "summary": json.loads((out / "shadow_summary.json").read_text())
           if (out / "shadow_summary.json").exists() else None}
    if not ok:
        log = build / "run.log"
        res["log_tail"] = log.read_text().splitlines()[-30:] if log.exists() else ["no run.log"]
    if res["summary"] is not None:
        divs = json.loads((out / "divergences.json").read_text()) if (out / "divergences.json").exists() else {}
        (out / "divergences.md").write_text(report(unit, res, divs))
    return res


def fmt(d):

    """Purpose: A dict of port values on one line."""
    return " ".join(f"{k}={v}" for k, v in d.items())


def report(unit, res, divs):

    """Purpose: The divergences as Markdown: the run's size, a table of classes, then each class's examples."""
    s = res["summary"]
    lines = [f"# Differential run of `{unit}`", "",
             f"Seeds {', '.join(map(str, s['seeds_run']))} of {', '.join(map(str, s['seeds_asked']))}, "
             f"{s['cycles_asked']} clocks each after the opening reset. {s['compares']} output values compared, "
             f"{s['dont_care']} left undefined by the model (None). Parameters as built: "
             f"{fmt(s['parameters']) or 'none'}. Harness time {s.get('secs')} s.", ""]
    if s["errors"]:
        lines += ["**The model broke:** " + "; ".join(s["errors"]), ""]
    if not divs:
        return "\n".join(lines + ["No divergences: the model and the RTL agree on every compared value.", ""])
    lines += ["| Class | Output | Clocks diverging | Episodes | Seeds | First (seed, clock) |",
              "|---|---|---:|---:|---|---|"]
    for c, k in divs.items():
        lines.append(f"| `{c}` | {k['output']} | {k['count']} | {k['episodes']} | {', '.join(map(str, k['seeds']))} | "
                     f"{k['first']['seed']}, {k['first']['clock']} |")
    for c, k in divs.items():
        lines += ["", f"## `{c}`", "", f"The onset of each of the first {len(k['examples'])} episodes, with the "
                  "clocks before it.", ""]
        for e in k["examples"]:
            lines += [f"Seed {e['seed']}, clock {e['clock']}{' (in reset)' if e['in_reset'] else ''}: "
                      f"model {k['output']}={e['model']}, RTL {k['output']}={e['rtl']}; inputs {fmt(e['inputs'])}", "",
                      "| Clock | Inputs | RTL outputs | Model outputs |", "|---:|---|---|---|"]
            lines += [f"| {h['clock']} | {fmt(h['inputs'])} | {fmt(h['rtl'])} | {fmt(h['model'])} |"
                      for h in e["history"]]
            lines.append("")
    return "\n".join(lines) + "\n"


def main():

    """Purpose: The command line in the file header."""
    ap = argparse.ArgumentParser(description="the differential harness for one unit")
    ap.add_argument("--unit", required=True)
    ap.add_argument("--model")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int)
    ap.add_argument("--cycles", type=int)
    ap.add_argument("--first-seed", type=int)
    ap.add_argument("--profile")
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    if not a.probe and not a.model:
        sys.exit("--model is required unless --probe")
    res = run(a.unit, a.out, None if a.probe else pathlib.Path(a.model).resolve(), a.seeds, a.cycles,
              a.first_seed, a.profile)
    s = res["summary"]
    print(f"{a.unit}: harness {'ran' if res['ok'] else 'FAILED'} in {res['secs']} s"
          + (f"; {len(s['classes'])} divergence class(es), {sum(k['count'] for k in s['classes'].values())} "
             f"clocks diverging; report {pathlib.Path(a.out) / 'divergences.md'}" if s else ""))
    if not res["ok"]:
        print("\n".join(res["log_tail"]))
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
