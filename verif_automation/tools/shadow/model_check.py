#!/usr/bin/env python3
#
# Filename:         model_check.py
#
# File Description: The checks a shadow model must pass before the harness
#                   runs it, and the one way the harness loads it. A shadow
#                   model is a plain Python file holding a class ShadowModel
#                   with the API in API.md; it is written from a module's
#                   contract alone, so it may compute and nothing else.
#
#                   static   the file parses; it imports only pure standard
#                            modules (ALLOWED_IMPORTS); it calls none of
#                            FORBIDDEN_NAMES, touches no dunder name or
#                            attribute but __init__, and names no path into
#                            the RTL, checkers or testbenches
#                   smoke    in a separate, isolated interpreter: the file
#                            imports, ShadowModel(params) builds, reset() runs,
#                            and step() answers SMOKE_CYCLES clocks of random
#                            inputs with a value - an int or None - for exactly
#                            the unit's outputs
#
#                   Usage: model_check.py static <model.py>
#                          model_check.py smoke  <model.py> <interface.json>
#                   Exit 0 when the check passes; the problems on stdout,
#                   one per line, otherwise.
#
# Global variables: CLASS, ALLOWED_IMPORTS, FORBIDDEN_NAMES, PATH_HINTS,
#                   SMOKE_CYCLES, SMOKE_TIMEOUT - see below

import ast
import importlib.util
import json
import random
import subprocess
import sys

# CLASS: the class a model file must define
CLASS = "ShadowModel"
# ALLOWED_IMPORTS: the only modules a model may import - pure computation
ALLOWED_IMPORTS = {"math", "itertools", "collections", "dataclasses", "enum", "typing", "functools", "operator"}
# FORBIDDEN_NAMES: builtins that reach outside the model or run text as code
FORBIDDEN_NAMES = {"open", "exec", "eval", "compile", "__import__", "input", "breakpoint", "globals", "locals",
                   "vars", "getattr", "setattr", "delattr", "help", "exit", "quit", "memoryview"}
# PATH_HINTS: text in a string literal that points into the design or its tests
PATH_HINTS = ("rtl-systemverilog", "rtl-verilog", "sva/", "tb/", "build/")
# SMOKE_CYCLES: clocks the smoke test steps the model
SMOKE_CYCLES = 50
# SMOKE_TIMEOUT: seconds the smoke test may take
SMOKE_TIMEOUT = 60


def static_problems(path):

    """Purpose: Every rule in the file header's static list that the file breaks, as text."""
    try:
        tree = ast.parse(open(path).read(), filename=str(path))
    except SyntaxError as e:
        return [f"the model does not parse: line {e.lineno}: {e.msg}"]
    problems = []
    for n in ast.walk(tree):
        line = getattr(n, "lineno", "?")
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split(".")[0] not in ALLOWED_IMPORTS:
                    problems.append(f"line {line}: imports {a.name} - only {', '.join(sorted(ALLOWED_IMPORTS))}")
        elif isinstance(n, ast.ImportFrom):
            if n.level or (n.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                problems.append(f"line {line}: imports from {'.' * n.level}{n.module or ''} - only "
                                f"{', '.join(sorted(ALLOWED_IMPORTS))}")
        elif isinstance(n, ast.Name) and (n.id in FORBIDDEN_NAMES or n.id.startswith("__")):
            problems.append(f"line {line}: uses {n.id}")
        elif isinstance(n, ast.Attribute) and n.attr.startswith("__") and n.attr != "__init__":
            problems.append(f"line {line}: uses the attribute {n.attr}")
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            hit = [h for h in PATH_HINTS if h in n.value]
            if hit:
                problems.append(f"line {line}: a string names a path ({hit[0]})")
    if not any(isinstance(n, ast.ClassDef) and n.name == CLASS for n in tree.body):
        problems.append(f"no class {CLASS} at the top level of the file")
    return problems


def load(path):

    """
    Purpose: The ShadowModel class of the file at path, imported under a
             private module name, with no bytecode written beside it (the
             agent's out/ folder must hold only the model).
    """
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("shadow_model_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, CLASS)


def output_problems(out, widths):

    """
    Purpose: What is wrong with one step()'s answer: it must be a dict with
             exactly the unit's outputs as keys, each an int within the
             output's width (a bool counts as 0 or 1) or None.
    """
    if not isinstance(out, dict):
        return [f"step() returned {type(out).__name__}, not a dict of outputs"]
    problems = []
    if set(out) != set(widths):
        missing, extra = sorted(set(widths) - set(out)), sorted(set(out) - set(widths))
        problems.append("step() keys differ from the outputs" + (f"; missing {', '.join(missing)}" if missing else "")
                        + (f"; not outputs {', '.join(map(str, extra))}" if extra else ""))
    for k, v in out.items():
        if k in widths and v is not None:
            if not isinstance(v, int) or v < 0 or v >= (1 << widths[k]):
                problems.append(f"step() gave {k} = {v!r}: an int from 0 to {(1 << widths[k]) - 1}, or None")
    return problems


def smoke(path, interface):

    """Purpose: Build, reset and step the model with random inputs; the problems found."""
    rng = random.Random(1)
    try:
        cls = load(path)
        m = cls(dict(interface["parameters"]))
        m.reset()
        for _ in range(SMOKE_CYCLES):
            ins = {k: rng.randrange(1 << w) for k, w in interface["inputs"].items()}
            p = output_problems(m.step(ins), interface["outputs"])
            if p:
                return p
    except Exception as e:  # the model's own error is the finding
        return [f"the model raised {type(e).__name__}: {e}"]
    return []


def smoke_isolated(path, interface_file):

    """Purpose: smoke() in a separate interpreter started with -I, with a time limit."""
    try:
        p = subprocess.run([sys.executable, "-I", __file__, "smoke", str(path), str(interface_file)],
                           capture_output=True, text=True, timeout=SMOKE_TIMEOUT)
    except subprocess.TimeoutExpired:
        return [f"the smoke test did not finish within {SMOKE_TIMEOUT} s"]
    return [] if p.returncode == 0 else ((p.stdout + p.stderr).strip().splitlines()[-5:] or ["smoke test failed"])


def main():

    """Purpose: The command line in the file header."""
    if len(sys.argv) < 3 or sys.argv[1] not in ("static", "smoke"):
        sys.exit(__doc__ or "usage: model_check.py static|smoke <model.py> [interface.json]")
    if sys.argv[1] == "static":
        problems = static_problems(sys.argv[2])
    else:
        problems = smoke(sys.argv[2], json.load(open(sys.argv[3])))
    print("\n".join(problems))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
