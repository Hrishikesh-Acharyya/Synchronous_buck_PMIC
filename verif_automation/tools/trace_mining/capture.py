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
#                   Output, under verif_automation/build/trace_mining/<module>/:
#                     tb/ and shadow/  the builds, each with its VCD
#                     traces.json      the manifest the miner reads
#
#                   Usage: capture.py --module pgood_gen [--no-shadow] [--seed N]
#                                     [--seeds N] [--cycles N]
#
# Global variables: HERE, REPO, OUT, CONTRACT, SHADOW, LOCALPARAM, NULL_MODEL
#                   - see below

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
    if not files:
        return []
    text = re.sub(r"/\*.*?\*/|//[^\n]*", " ", files[0].read_text(errors="replace"), flags=re.S)
    rx = re.compile(rf"\b{re.escape(module)}\s*(?:#\s*\((?:[^()]|\([^()]*\))*\))?\s*(\w+)\s*\(")
    return rx.findall(text)


def dut_scope(vcd, ports, module):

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
    names = set(instance_names(module)) | {module}
    named = [s for s in found if s.split(".")[-1] in names]
    if named:
        return min(named, key=lambda s: (s.count("."), s))
    return min(found, key=lambda s: (-len(scopes[s]), s.count("."), s)) if found else None


def describe(vcd_path, contract):

    """
    Purpose: What one VCD holds of the module: its scope, and for each
             variable directly in it the name, width and role (input,
             output, internal, parameter or localparam), with the
             parameters' values read at the first clock edge. Raises
             SystemExit when no scope holds the module's ports.
    """
    vcd = V.Vcd(vcd_path)
    ports = {p["name"]: p["direction"] for p in contract["ports"]}
    scope = dut_scope(vcd, ports, contract["unit"])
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
    return {"port": r["port"], "active": int(r["active"])} if r else None


def tb_trace(module, out, seed):

    """
    Purpose: Run the module's own testbench with WAVES=1 into out/tb and
             return the trace's record (None, with the reason, when the
             module has no SystemVerilog testbench or the run did not pass).
    """
    target, top = R.target_of(module)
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
    return {"name": "testbench", "kind": "testbench", "target": target, "vcd": str(vcd.relative_to(REPO)),
            "verdict": verdict, "seed": seed, "secs": round(time.time() - start, 1),
            "command": f"make -C sim {target} WAVES=1 (RANDOM_SEED={seed})"}, ""


def shadow_trace(module, out, contract_file, contract, seeds, cycles):

    """
    Purpose: Run the shadow harness's stimulus for the module, with a model
             that compares nothing, into out/shadow with a VCD dumped, and
             return the trace's record (None, with the reason, when the
             module has no stimulus profile or the run did not finish).
    """
    ppath, profile = RS.profile_of(module)
    if ppath is None:
        return None, f"no stimulus profile tools/shadow/profiles/{module}.json: shadow stimulus not captured"
    try:
        stimulus.clock_and_reset(contract, profile)
    except ValueError as e:
        return None, f"the shadow harness cannot drive it: {e}"
    n_seeds, n_cycles, first = RS.size(profile, seeds, cycles)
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
    start = time.time()
    cmd = ["bash", str(RS.RUNNER), str(build), "shadow", f"{module}_shadow", str(SHADOW), flags, *RS.rtl_sources()]
    try:
        subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=RS.RUN_TIMEOUT, cwd=REPO / "sim")
    except subprocess.TimeoutExpired:
        return None, "the shadow harness ran out of time"
    summary = sh / "shadow_summary.json"
    s = json.loads(summary.read_text()) if summary.exists() else {}
    if not s or s.get("errors") or len(s.get("seeds_run", [])) != n_seeds:
        return None, f"the shadow harness did not run every seed: {', '.join(s.get('errors') or []) or 'no summary'}"
    if not (build / "dump.vcd").exists():
        return None, "the shadow harness ran but wrote no dump.vcd"
    return {"name": "shadow", "kind": "shadow", "vcd": str((build / "dump.vcd").relative_to(REPO)),
            "verdict": "ran", "seeds": s["seeds_run"], "cycles": n_cycles,
            "profile": str(ppath.relative_to(REPO)), "parameters_asked": profile.get("parameters") or {},
            "secs": round(time.time() - start, 1),
            "command": f"tools/shadow harness, null model, SUITE_VARS=\"SHADOW_UNIT={module} VERILATOR_TRACE=1\""}, ""


def capture(module, shadow=True, seed=1, seeds=None, cycles=None):

    """
    Purpose: Capture every trace of the module and write the manifest
             traces.json. Returns the manifest.
    """
    contract_file, contract = contract_of(module)
    out = OUT / module
    out.mkdir(parents=True, exist_ok=True)
    traces, skipped = [], []
    for name, fn in (("testbench", lambda: tb_trace(module, out, seed)),
                     ("shadow", lambda: shadow_trace(module, out, contract_file, contract, seeds, cycles))):
        if name == "shadow" and not shadow:
            skipped.append({"trace": name, "why": "left out (--no-shadow)"})
            continue
        print(f"{module}: capturing the {name} trace ...", flush=True)
        rec, why = fn()
        if rec is None:
            skipped.append({"trace": name, "why": why})
            print(f"    skipped: {why}", flush=True)
            continue
        rec.update(describe(REPO / rec["vcd"], contract))
        traces.append(rec)
        print(f"    {rec['vcd']} (scope {rec['scope']}, {rec['secs']} s)", flush=True)
    manifest = {"module": module, "contract": str(contract_file.relative_to(REPO)),
                "commit": subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                                         text=True).stdout.strip(),
                "clock": clock_of(contract), "reset": reset_of(contract), "traces": traces, "skipped": skipped}
    (out / "traces.json").write_text(json.dumps(manifest, indent=1) + "\n")
    if not traces:
        sys.exit(f"{module}: no trace captured - nothing to mine")
    return manifest


def main():

    """Purpose: The command line in the file header."""
    ap = argparse.ArgumentParser(description="capture a module's passing runs as VCD for the trace miner")
    ap.add_argument("--module", required=True)
    ap.add_argument("--no-shadow", action="store_true", help="the testbench trace only")
    ap.add_argument("--seed", type=int, default=1, help="the testbench's RANDOM_SEED (default 1)")
    ap.add_argument("--seeds", type=int, help="shadow stimulus seeds (default: the profile's)")
    ap.add_argument("--cycles", type=int, help="shadow stimulus clocks per seed (default: the profile's)")
    a = ap.parse_args()
    m = capture(a.module, not a.no_shadow, a.seed, a.seeds, a.cycles)
    print(f"{a.module}: {len(m['traces'])} trace(s); manifest {(OUT / a.module / 'traces.json').relative_to(REPO)}")


if __name__ == "__main__":
    main()
