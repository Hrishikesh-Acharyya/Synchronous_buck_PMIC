#
# Filename:         shadow_harness.py
#
# File Description: The differential harness, as a cocotb test module. The
#                   unit under test is the RTL module itself, the top level
#                   of the build (TOPLEVEL); no testbench and no checker is
#                   compiled with it. For every seed it resets the unit,
#                   drives every input with the seeded stimulus of
#                   stimulus.py, steps the shadow model once per rising clock
#                   edge with the inputs the unit sampled there, and compares
#                   every output the model predicts with the one the RTL
#                   shows just after that edge (API.md, "Timing").
#
#                   A difference is a divergence. Divergences are grouped
#                   into classes - one per output for a vector, one per
#                   output and pair of values for a single bit (PGOOD/
#                   model0_rtl1). An episode is a run of consecutive clocks
#                   in one class; the onsets of the first EXAMPLES episodes of
#                   each class are kept with the HISTORY clocks before them. The harness
#                   never stops on a divergence: it is data for the model's
#                   author. It stops a seed, and fails the test, only when
#                   the model itself breaks (raises, or answers outside the
#                   API).
#
#                   With no model (SHADOW_MODEL empty) it only probes: it
#                   writes the unit's interface - parameter values as built,
#                   port widths, clock and reset - and runs no clocks.
#
#                   Read from the environment (set by run_shadow.py):
#                     SHADOW_CONTRACT  the unit's contract, build/contract/<unit>.json
#                     SHADOW_PROFILE   the stimulus profile, or empty
#                     SHADOW_MODEL     the model file, or empty to probe
#                     SHADOW_OUT       where the results are written
#                     SHADOW_SEEDS, SHADOW_FIRST_SEED, SHADOW_CYCLES - the run's size
#                   Writes to SHADOW_OUT: interface.json, and after a model
#                   run shadow_summary.json and divergences.json.
#
# Global variables: PERIOD_NS, EXAMPLES, HISTORY - see below

import collections
import json
import os
import pathlib
import time

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, ReadOnly, RisingEdge

import model_check
import stimulus

# PERIOD_NS: the harness clock period; only the order of edges matters
PERIOD_NS = 10
# EXAMPLES: episode onsets kept per divergence class
EXAMPLES = 10
# HISTORY: clocks of inputs and outputs kept before each example
HISTORY = 8


def read(sig):

    """Purpose: A port's value as an unsigned int, or "x" when it is not 0/1 on every bit."""
    v = sig.value
    return int(v) if v.is_resolvable else "x"


def interface(dut, contract, profile):

    """
    Purpose: The unit as built: clock, reset, the width of every input and
             output, and every contract parameter's value (read from the
             build; else the profile's override; else None).
    """
    clock, reset = stimulus.clock_and_reset(contract, profile)
    ins, outs = {}, {}
    for p in contract["ports"]:
        if p["name"] == clock:
            continue
        (ins if p["direction"] == "input" else outs)[p["name"]] = len(getattr(dut, p["name"]))
    params, unread = {}, []
    for p in contract["parameters"]:
        try:
            params[p["name"]] = int(getattr(dut, p["name"]).value)
        except (AttributeError, TypeError, ValueError):
            params[p["name"]] = (profile.get("parameters") or {}).get(p["name"])
            unread.append(p["name"])
    return {"unit": contract["unit"], "clock": clock, "reset": reset, "inputs": ins, "outputs": outs,
            "parameters": params, "parameters_unread": unread}


def class_of(name, width, model, rtl):

    """Purpose: The divergence class of one difference on one output."""
    return f"{name}/model{model}_rtl{rtl}" if width == 1 else f"{name}/value"


@cocotb.test()
async def shadow_compare(dut):

    """
    Purpose: Probe the unit, then - with a model - run every seed and
             compare every output on every clock. Writes the results even
             when the model breaks.
    """
    contract = json.loads(pathlib.Path(os.environ["SHADOW_CONTRACT"]).read_text())
    profile = stimulus.load_profile(os.environ.get("SHADOW_PROFILE"))
    out = pathlib.Path(os.environ["SHADOW_OUT"])
    out.mkdir(parents=True, exist_ok=True)
    itf = interface(dut, contract, profile)
    (out / "interface.json").write_text(json.dumps(itf, indent=1) + "\n")
    model_file = os.environ.get("SHADOW_MODEL", "")
    if not model_file:
        return
    seeds = int(os.environ.get("SHADOW_SEEDS", stimulus.DEFAULT_SEEDS))
    first = int(os.environ.get("SHADOW_FIRST_SEED", 1))
    cycles = int(os.environ.get("SHADOW_CYCLES", stimulus.DEFAULT_CYCLES))
    clk = getattr(dut, itf["clock"])
    outs = itf["outputs"]
    summary = {"unit": itf["unit"], "seeds_asked": list(range(first, first + seeds)), "cycles_asked": cycles,
               "seeds_run": [], "cycles_run": {}, "reset_cycles": {}, "compares": 0, "dont_care": 0, "errors": [],
               "parameters": itf["parameters"], "classes": {}}
    examples = collections.defaultdict(list)
    cocotb.start_soon(Clock(clk, PERIOD_NS, units="ns").start())
    started = time.time()
    try:
        cls = model_check.load(model_file)
        for seed in summary["seeds_asked"]:
            stim = stimulus.Stimulus(seed, itf["inputs"], profile, itf["reset"])
            model = cls(dict(itf["parameters"]))
            model.reset()
            ins = stim.values.copy()
            for name, v in ins.items():
                getattr(dut, name).value = v
            history = collections.deque(maxlen=HISTORY)
            last = {}
            n_reset = stim.reset_left
            total = n_reset + cycles
            for cyc in range(total):
                await RisingEdge(clk)
                await ReadOnly()
                rtl = {o: read(getattr(dut, o)) for o in outs}
                exp = model.step(dict(ins))
                bad = model_check.output_problems(exp, outs)
                if bad:
                    raise RuntimeError(f"seed {seed} clock {cyc}: " + "; ".join(bad))
                for o, w in outs.items():
                    if exp[o] is None:
                        summary["dont_care"] += 1
                        continue
                    summary["compares"] += 1
                    if exp[o] != rtl[o]:
                        c = class_of(o, w, exp[o], rtl[o])
                        k = summary["classes"].setdefault(c, {"output": o, "count": 0, "episodes": 0,
                                                              "seeds": [], "first": {"seed": seed, "clock": cyc}})
                        k["count"] += 1
                        if seed not in k["seeds"]:
                            k["seeds"].append(seed)
                        onset = last.get(c) != cyc - 1
                        last[c] = cyc
                        k["episodes"] += onset
                        if onset and len(examples[c]) < EXAMPLES:
                            examples[c].append({"seed": seed, "clock": cyc, "inputs": dict(ins),
                                                "model": exp[o], "rtl": rtl[o], "in_reset": stim.in_reset(),
                                                "history": list(history)})
                history.append({"clock": cyc, "inputs": dict(ins), "rtl": dict(rtl),
                                "model": {o: exp[o] for o in outs}})
                await FallingEdge(clk)
                # the outputs read after this edge go to the stimulus, so a
                # states group can wait on one (stimulus.StateGroup)
                ins = stim.next(rtl)
                for name, v in ins.items():
                    getattr(dut, name).value = v
            summary["seeds_run"].append(seed)
            summary["cycles_run"][str(seed)] = cycles
            summary["reset_cycles"][str(seed)] = n_reset
    except Exception as e:  # the model broke: recorded, and the test fails
        summary["errors"].append(f"{type(e).__name__}: {e}")
        raise
    finally:
        summary["secs"] = round(time.time() - started, 1)
        (out / "shadow_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
        (out / "divergences.json").write_text(json.dumps(
            {c: dict(summary["classes"][c], examples=examples[c]) for c in sorted(summary["classes"])},
            indent=1) + "\n")
