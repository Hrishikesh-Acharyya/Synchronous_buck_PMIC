#!/usr/bin/env python3
#
# Filename:         close_gaps.py
#
# File Description: The AI step that closes the gaps mutation testing found.
#                   A survivor the designer has decided is a gap (make
#                   decide AS=gap) names a check or test that is missing. An
#                   AI agent - Claude Code, run here in its non-interactive
#                   mode - writes the missing checkers, in a scratch folder,
#                   under the rules in tasks/close_gaps/RULES.md. Nothing in
#                   the repository changes until the designer promotes the
#                   result.
#
#                   The flow, one command per step (each is a make target):
#                     run      make close_gaps     the agent writes checkers in
#                                                  scratch; a gate checks them
#                     recheck  make close_recheck  the gate again, no AI, after a
#                                                  hand edit of the scratch files
#                     mutate   make close_mutate   the gap mutants are run
#                                                  against the scratch checkers
#                     show     make close_show     the new files, the diff of
#                                                  any edit, and the results
#                     promote  make close_promote  the designer copies the
#                                                  result into the repository
#                   and then make mutate IDS=... on the real tree is the
#                   verification that counts.
#
#                   A gap the testbench never drives needs stimulus. A
#                   single-file SystemVerilog testbench takes inserted test
#                   groups; a folder-style cocotb testbench (the host_if
#                   suite of reg_file and spi_slave) takes new cocotb tests,
#                   appended to its test module under one marked header that
#                   separates the AI-written tests from the designer's.
#
#                   What the agent sees: that module's checker and testbench,
#                   the shared checker helpers, and the gap groups. Not the
#                   RTL, not other modules, not the mutation records. What it
#                   may write: only its out/ folder, and only the paths in
#                   RULES.md. Both are enforced by a permission settings file
#                   generated for the run, and checked again by the gate.
#
#                   The gate (deterministic, run after the agent answers):
#                     1. only allowed paths were written, with allowed names
#                     2. the real RTL, checkers and testbenches are unchanged
#                     3. no escape constructs; an edited checker kept every
#                        assertion / cover / property it had, and every
#                        changed line is listed for the designer's approval
#                     4. the new file passes make lint; added cocotb code
#                        parses, sits under the AI-written header and keeps
#                        the suite's test structure (Purpose docstring,
#                        start_test ... check_sva)
#                     5. the module's testbench passes on the real RTL with
#                        the new checkers bound, the new covers are hit, and
#                        every new cocotb test ran and passed
#                   A failed gate gives the agent one more attempt, shown the
#                   failures; a second failure ends the run as rejected.
#
#                   Usage: close_gaps.py run     [--modules m] [--ids a,b] [--model N] [--effort E]
#                                                [--dry-run] [--no-record]
#                          close_gaps.py load    --modules m --from <evidence/ai_runs folder>
#                          close_gaps.py recheck --modules m [--run NAME]
#                          close_gaps.py mutate  --modules m [--run NAME] [--jobs N]
#                          close_gaps.py show    --modules m [--run NAME]
#                          close_gaps.py promote --modules m [--run NAME] [--approve-edits]
#
# Global variables: REPO, TASK, WORK, MAX_ATTEMPTS, ESCAPES, LABEL, SIM_TIMEOUT
#                   - see below

import argparse
import ast
import concurrent.futures
import datetime
import difflib
import hashlib
import json
import os
import pathlib
import re
import shutil
import pickle
import subprocess
import sys
import xml.etree.ElementTree

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "tools" / "mutation"))
import record as REC  # noqa: E402
import run_mutation as R  # noqa: E402
import triage_mutants as T  # noqa: E402

# REPO: the repository root
REPO = R.REPO
# TASK: the task folder - rules, instructions and output schema
TASK = HERE.parent / "tasks" / "close_gaps"
# WORK: where the scratch workspaces go - inside the repository so they can be
#       opened from any checkout, in build/ which git ignores:
#       WORK/<module>/<run>/{agent,tree,mutants}
WORK = REPO / "verif_automation" / "build" / "gap_closure"
# MAX_ATTEMPTS: requests per run - the first, and up to two more, each shown what the gate refused
MAX_ATTEMPTS = 3
# SIM_TIMEOUT: seconds allowed for one testbench run (a hung simulation is killed)
SIM_TIMEOUT = 3600
# ESCAPES: constructs a checker may not contain
ESCAPES = re.compile(r"\$(finish|fatal|stop|system|fopen|fwrite|fdisplay|readmem\w*|deposit|root)\b|"
                     r"\b(force|release)\b|\$(?:c|cast)\s*\(|`include|\bimport\s+\"DPI")
# LABEL: how an assertion, cover or property is named in a checker
LABEL = re.compile(r"\b(\w+)\s*:\s*(?:assert|assume|cover)\b|\b(?:property|sequence)\s+(\w+)")
# FILES_SHARED: the shared checker helpers the agent may read
FILES_SHARED = ("sva/sva_pkg.sv", "sva/template_sva.sv", "sva/bind_sva.sv")
# WRITTEN: the outcomes that mean the agent wrote files for the group
WRITTEN = ("checker_written", "stimulus_added", "checker_and_stimulus")
# HINTS: what to do about the Verilator warnings the agent has met, appended to the
#        gate's failure text
HINTS = {
    "PROCASSINIT": "do not give a declaration an initial value when an always block also assigns it. "
                   "Declare it plainly (`logic [W-1:0] x;`) and set its reset value inside the block's own "
                   "`if (!rst_n)` branch, as the existing checker does.",
    "UNUSEDSIGNAL": "narrow the signal to the bits that are read - e.g. an input argument `logic [ON_TIME_W-1:0]` "
                    "instead of `int` - or use every bit; do not silence the warning with lint_off.",
    "WIDTH": "make both sides the same width with an explicit cast, e.g. `W'(x)`.",
}
# PY_HEADER: the comment line that opens the AI-written section of a cocotb test module
PY_HEADER = re.compile(r"AI-written.*gap[\s_-]*closure|gap[\s_-]*closure.*AI-written", re.I)
# PY_ESCAPES: what added cocotb code may not use - system modules, files,
#             dynamic code, simulator writes that bypass the ports
#             (Force / Freeze / Release / Deposit), and the ways to make a
#             failing test pass (expect_fail, skip, pass_test)
PY_ESCAPES = re.compile(r"\b(?:import\s+(?:os|sys|subprocess|shutil|socket|pathlib|importlib|ctypes)\b|"
                        r"from\s+(?:os|sys|subprocess|shutil|socket|pathlib|importlib|ctypes)\b|"
                        r"open\s*\(|exec\s*\(|eval\s*\(|compile\s*\(|__import__|"
                        r"Force\b|Freeze\b|Release\b|Deposit\b|setimmediatevalue|"
                        r"expect_fail|expect_error|skip\s*=(?!\s*not\s+TELEMETRY\b)|pass_test)")
# PY_DEEP_WRITE: a write below the testbench top (dut.u_x.sig.value = ...): added
#                stimulus drives the top-level ports only, as rule 14 bans
#                hierarchical writes in SystemVerilog
PY_DEEP_WRITE = re.compile(r"\bdut\.\w+\.[\w.\[\]]+\.value\s*=(?!=)")
# PY_STRIP: comments and string literals, blanked before the escape search
PY_STRIP = re.compile(r'#[^\n]*|"""[\s\S]*?"""|' + r"'''[\s\S]*?'''|" + r'"(?:\\.|[^"\\\n])*"|' + r"'(?:\\.|[^'\\\n])*'")
# NO_SVA_TARGETS: sim targets whose testbench binds no checkers (the plain-Verilog integration
#                 testbench of pmic_top): a checker file is never seen by their run, so a gap
#                 there is closed by stimulus and the testbench's own check tasks only
NO_SVA_TARGETS = ("tb_top", "tb_top_notel")
# PROTECTED: repository folders the agent is denied by name
PROTECTED = ("rtl-systemverilog", "rtl-verilog", "sva", "tb", "sim", "verif_automation/evidence",
             "verif_automation/ai", "verif_automation/tools", ".git")
# TREE_DIRS: what the scratch build tree holds - everything a testbench
#            run needs, copied, and the linter
TREE_DIRS = ("sim", "sva", "tb", "rtl-systemverilog", "verif_automation/tools/lint")


def sha_tree(*roots):

    """
    Purpose: One hash over the names and bytes of every file under the given
             repository folders - to show that a run changed nothing.
    """
    h = hashlib.sha256()
    for root in roots:
        for p in sorted((REPO / root).rglob("*")):
            if p.is_file() and ".git" not in p.parts:
                h.update(str(p.relative_to(REPO)).encode())
                h.update(p.read_bytes())
    return h.hexdigest()


def module_files(module):

    """
    Purpose: The repository paths that make up one module's world for this
             step: its checker (a file) and its testbench (a file, or the
             folder that holds it). Returns (sva_file, tb_path).
    """
    sva = sorted((REPO / "sva").glob(f"*/{module}_sva.sv"))
    if not sva:
        sys.exit(f"{module}: no checker sva/*/{module}_sva.sv")
    _, top = R.target_of(module)
    cocotb_dir = R.COCOTB_DIRS.get(top)
    folder = [p for p in (REPO / "tb").rglob("*") if p.is_dir() and p.name == (cocotb_dir or top[:-3])]
    files = [] if cocotb_dir else [p for p in (REPO / "tb").rglob(f"{top}.*") if p.is_file()]
    # the testbench file the module's sim target runs wins over a folder that merely
    # shares its name (pmic_top: tb/pmic_top_tb.v is run, tb/top/pmic_top is a separate cocotb suite)
    tb = files[0] if files else (folder[0] if folder else None)
    if tb is None:
        sys.exit(f"{module}: no testbench found for {top}")
    return sva[0].relative_to(REPO), tb.relative_to(REPO)


def extendable(tb):

    """
    Purpose: The one testbench file the agent may extend: the testbench
             itself when it is a single SystemVerilog file, or - for a
             folder-style cocotb testbench - its test module (the MODULE
             its Makefile names), which takes new tests in a marked
             AI-written section. None when neither exists.
    """
    if tb is None:
        return None
    if (REPO / tb).is_file():
        return tb
    mk = REPO / tb / "Makefile"
    m = re.search(r"(?m)^MODULE\s*[:?]?=\s*(\w+)", mk.read_text()) if mk.exists() else None
    f = tb / f"{m.group(1)}.py" if m else None
    return f if f is not None and (REPO / f).is_file() else None


def gap_groups(module, only):

    """
    Purpose: The gap groups of a module from its record: each decision of
             gap with the mutants of it that are still alive and still
             decided gap. Returns a list of dicts (numbered from 1).
    """
    rec = REC.load(module)
    by_id = {e["id"]: e for e in rec["mutants"].values()}
    out, by_reason = [], {}
    for r in rec["runs"]:
        if r["kind"] != "decision" or r["decision"] != "gap":
            continue
        for i in r["mutants"]:
            e = by_id.get(i)
            if e is None or REC.state(e) != "survived" or (REC.decision(e) or {}).get("decision") != "gap":
                continue
            # a mutant decided gap again, with a new reason, belongs to its newest decision only
            if REC.decision(e).get("reason", r["reason"]) != r["reason"]:
                continue
            if only and i not in only:
                continue
            # decisions with the same reason are one gap: one group, once
            g = by_reason.get(r["reason"])
            if g is None:
                g = by_reason[r["reason"]] = {"group": len(out) + 1, "missing": r["reason"],
                                              "decision_run": r["n"], "mutants": []}
                out.append(g)
            if i not in {m["id"] for m in g["mutants"]}:
                g["mutants"].append({"id": i, "operator": e["operator"], "description": e["description"]})
    return out


def write_settings(path, agent, repo):

    """
    Purpose: The permission settings for one run: read the workspace, write
             only out/, nothing else - not the repository's RTL, checkers,
             testbenches, records or tools, not the shell, not the network.
             The agent's folder is inside the repository's ignored build/
             folder, so those folders are denied by name.
    """
    path.write_text(json.dumps({"permissions": {"defaultMode": "dontAsk",
        "allow": ["Read(./**)", "Grep(./**)", "Glob(./**)", "Edit(./out/**)", "Write(./out/**)"],
        "deny": [f"Read(/{agent.parent / 'tree'}/**)", f"Read(/{agent.parent / 'mutants'}/**)", "Bash", "WebFetch", "WebSearch", "Agent", "NotebookEdit", "mcp__*",
                 *[f"{op}(/{repo / d}/**)" for d in PROTECTED for op in ("Read", "Edit", "Write")],
                 "Edit(./ref/**)", "Write(./ref/**)", "Edit(./gaps.json)", "Write(./gaps.json)"]}}, indent=1))


def agent_command(model, effort, settings):

    """
    Purpose: The Claude Code command for one request: the same as the other
             AI steps (triage_mutants.command) but with the tools to write
             into out/ and this run's own settings file.
    """
    cmd = T.command(model, TASK, effort)
    cmd[cmd.index("--tools") + 1] = "Read,Grep,Glob,Write,Edit"
    cmd[cmd.index("--settings") + 1] = str(settings)
    return cmd


def seed_out(module, agent, sva, tb):

    """
    Purpose: Put a copy of each file the agent may extend into out/, where it
             is missing, so the agent adds to it with Edit (insertions) instead
             of retyping it. A copy left unchanged is dropped by the gate, so
             this runs again before every attempt.
    """
    ext = extendable(tb)
    out = agent / "out"
    if R.target_of(module)[0] not in NO_SVA_TARGETS and not (out / "sva" / sva.name).exists():
        shutil.copy2(REPO / sva, out / "sva" / sva.name)
    if ext is not None and not (out / "tb_additions" / ext.name).exists():
        shutil.copy2(REPO / ext, out / "tb_additions" / ext.name)


def prepare(module, groups, run_dir):

    """
    Purpose: Build the run's folders: agent/ (what the agent sees) and tree/
             (a scratch copy of the repository parts a testbench run needs).
             The agent's copy holds only this module's checker and
             testbench and the shared helpers.
    """
    sva, tb = module_files(module)
    agent = run_dir / "agent"
    for d in ("ref/sva", "ref/tb", "out/sva", "out/tb_additions"):
        (agent / d).mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / sva, agent / "ref" / "sva" / sva.name)
    seed_out(module, agent, sva, tb)
    for f in FILES_SHARED:
        shutil.copy2(REPO / f, agent / "ref" / "sva" / pathlib.Path(f).name)
    if (REPO / tb).is_dir():
        shutil.copytree(REPO / tb, agent / "ref" / "tb" / tb.name, dirs_exist_ok=True)
    else:
        shutil.copy2(REPO / tb, agent / "ref" / "tb" / tb.name)
    shutil.copy2(REPO / "verif_automation" / "tools" / "lint" / "RULES.md", agent / "ref" / "lint_RULES.md")
    (agent / "gaps.json").write_text(json.dumps(groups, indent=1) + "\n")
    return agent, prepare_tree(module, run_dir)[1], sva, tb


def prepare_tree(module, run_dir):

    """
    Purpose: A fresh scratch copy of the parts of the repository a testbench
             run needs (run_dir/tree), so that a gate run starts from the
             real files. Returns (agent folder, tree, checker file, testbench).
    """
    sva, tb = module_files(module)
    tree = run_dir / "tree"
    shutil.rmtree(tree, ignore_errors=True)
    for d in TREE_DIRS:
        shutil.copytree(REPO / d, tree / d, ignore=shutil.ignore_patterns("build", "__pycache__", "results.xml"))
    return run_dir / "agent", tree, sva, tb


def prompt_for(module, groups, failures):

    """
    Purpose: The prompt: the rules, the task with the gap groups filled in,
             and - on a second attempt - what the gate refused.
    """
    gaps = "\n\n".join(
        f"### Gap group {g['group']}\n\nMissing (the designer's words): {g['missing']}\n\n"
        + "\n".join(f"- `{m['id']}` ({m['operator']}): {m['description']}" for m in g["mutants"])
        for g in groups)
    _, tb = module_files(module)
    ext = extendable(tb)
    if ext is not None and R.target_of(module)[0] in NO_SVA_TARGETS:
        target = (f"This module is tested by the plain-Verilog integration testbench `ref/tb/{ext.name}`, which binds "
                  "NO checkers: a file in `out/sva/` is never run and kills nothing, and the gate refuses it. Close "
                  "every gap with stimulus - new test groups inserted into the testbench - and its own check tasks "
                  "(`check`-style PASS/FAIL tasks, as the testbench's existing groups use them), so that a mutant "
                  "makes a check FAIL. The file is already in `out/tb_additions/" + ext.name + "`: add to it in place "
                  "with the Edit tool, insertions only (rule 8); do not retype it. Plain Verilog-2005 only; keep "
                  "the file's phase numbering, comment layout and naming; drive the pins and SPI as the existing "
                  "phases do.")
    elif ext is None:
        target = "This module's testbench cannot be extended: report stimulus gaps as `needs_stimulus`."
    elif ext.suffix == ".py":
        target = (f"This module's testbench is the cocotb suite in `ref/tb/{tb.name}/`. New stimulus goes in new "
                  f"cocotb tests appended to its test module: copy `ref/tb/{tb.name}/{ext.name}` whole to "
                  f"`out/tb_additions/{ext.name}` and add your tests at its end, under the AI-written header "
                  "(rule 8b). The file is already there: add to it in place with the Edit tool, do not retype it. The "
                  "other files of the suite are read-only: use their helpers, do not change them.")
    else:
        target = (f"This module's testbench is the single SystemVerilog file `ref/tb/{ext.name}`. New stimulus "
                  f"goes in `out/tb_additions/{ext.name}` (already a copy of it: add to it in place with the Edit tool), "
                  "by insertion only (rule 8).")
    text = ((TASK / "RULES.md").read_text() + "\n---\n\n"
            + (TASK / "TASK.md").read_text().replace("{groups}", gaps).replace("{testbench}", target)
            .replace("<module>", module))
    if failures:
        text += ("\n## The previous attempt was refused\n\nThe files you wrote are still in `out/`. Fix them; "
                 "do not start again unless needed. The gate refused:\n\n" + "\n".join(f"- {f}" for f in failures) + "\n")
    return text


STRIP = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"', re.S)


def escapes_in(name, lines, added_at):

    """
    Purpose: Escape constructs on the added lines of a file, with comments and
             string literals blanked out first, so a word inside a message is
             not taken for code. Returns one problem per hit, each naming the
             construct, the line of the agent's file and what to do.
    """
    text = "\n".join(lines)
    clean = STRIP.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    out = []
    for m in ESCAPES.finditer(clean):
        n = clean.count("\n", 0, m.start())
        if n in added_at:
            out.append(f"3. {name} line {n + 1}: `{lines[n].strip()[:100]}` uses `{m.group(0).strip()}`, which "
                       "added code may not use (no $finish/$fatal/$stop, file or system calls, force/release, "
                       "hierarchical writes). Report failures through the existing assertion/note_failure style")
    return out


def cocotb_rules(name, lines, added_at):

    """
    Purpose: The checks on a cocotb test module the agent extended: the file
             still parses; every added line sits in one AI-written section
             that opens with the header comment (PY_HEADER) after the
             designer's code; the added code uses no escape (PY_ESCAPES) and
             writes no signal below the testbench top; and every new test
             keeps the suite's structure - an @cocotb.test() coroutine with
             a Purpose docstring that starts with start_test and ends with
             check_sva, so the bound assertions are counted for it too.
             Returns (problems, names of the new tests).
    """
    out, tests = [], []
    text = "\n".join(lines)
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return [f"4. {name} does not parse as Python: line {e.lineno}: {e.msg}"], tests
    heads = [i for i, l in enumerate(lines) if l.lstrip().startswith("#") and PY_HEADER.search(l)]
    if not heads:
        out.append(f"3. {name}: no AI-written section header. Open the added code with a comment block whose "
                   "title line reads `# AI-written tests - gap closure: groups <numbers> of the <module> gap "
                   "decisions`, after the last line of the designer's code")
    elif added_at:
        start = heads[0]
        while start > 0 and lines[start - 1].lstrip().startswith("#"):
            start -= 1
        early = sorted(j for j in added_at if j < start and lines[j].strip())
        if early:
            out.append(f"3. {name} line {early[0] + 1}: added above the AI-written header "
                       f"(`{lines[early[0]].strip()[:80]}`). Every added line goes below the header, after the "
                       "designer's code; the designer's part of the file is not touched")
    clean = PY_STRIP.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    for rx, what in ((PY_ESCAPES, "is not allowed in added cocotb code (system modules, files, dynamic code, "
                                  "Force/Deposit/Release writes, expect_fail/skip/pass_test)"),
                     (PY_DEEP_WRITE, "writes a signal below the testbench top; drive only the top-level ports "
                                     "(dut.<port>.value), as the existing helpers do")):
        for m in rx.finditer(clean):
            n = clean.count("\n", 0, m.start())
            if n in added_at:
                out.append(f"3. {name} line {n + 1}: `{lines[n].strip()[:100]}` - `{m.group(0).strip()}` {what}")
    names = [f.name for f in tree.body if isinstance(f, (ast.AsyncFunctionDef, ast.FunctionDef))]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        out.append(f"3. {name}: these names are defined twice, so the later one hides the earlier: {', '.join(dup)}")
    for f in tree.body:
        if not isinstance(f, (ast.AsyncFunctionDef, ast.FunctionDef)) or f.lineno - 1 not in added_at:
            continue
        is_test = any("cocotb.test" in ast.unparse(d) for d in f.decorator_list)
        doc = ast.get_docstring(f) or ""
        if "Purpose:" not in doc:
            out.append(f"3. {name} line {f.lineno}: `{f.name}` has no docstring with a `Purpose:` block, as every "
                       "function in the file has")
        if not is_test:
            continue
        tests.append(f.name)
        calls = [ast.unparse(c.func) for c in ast.walk(f) if isinstance(c, ast.Call)]
        if not isinstance(f, ast.AsyncFunctionDef) or not ({"start_test", "start"} & set(calls)) \
                or "check_sva" not in calls:
            out.append(f"3. {name} line {f.lineno}: test `{f.name}` must be an async test that begins with "
                       "`failures_before = await start_test(dut)` (or the suite's own `await start(dut, model)`) "
                       "and ends with `await check_sva(dut, failures_before)`, like the existing tests")
    return out, tests


def restore_unchanged(old, new):

    """
    Purpose: Lines the agent changed only in their whitespace (trailing spaces,
             an emptied blank line) and blank lines it dropped are put back as they were, so only real
             additions remain. Returns (old, new) with the originals restored.
    """
    new = list(new)
    for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if t == "replace" and i2 - i1 == j2 - j1 and all(a.strip() == b.strip() for a, b in zip(old[i1:i2], new[j1:j2])):
            new[j1:j2] = old[i1:i2]
    # blank lines the agent dropped (often the last line of the file) are put back,
    # from the end so the earlier positions stay right
    for t, i1, i2, j1, j2 in reversed(difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()):
        if t == "delete" and all(not x.strip() for x in old[i1:i2]):
            new[j1:j1] = old[i1:i2]
    return old, new


def labels_of(text):

    """Purpose: The names of the assertions, covers and properties in a checker."""
    return {a or b for a, b in LABEL.findall(text)}


def gate(module, agent, tree, sva, before, tb=None):

    """
    Purpose: The deterministic checks on what the agent wrote. Returns
             (problems, facts): problems is empty when every check passes;
             facts holds what the later steps and the record need.
    """
    problems, facts = [], {"sva_diff": [], "sva_changed": 0, "pkg_request": ""}
    out = agent / "out"
    allowed_sva = f"sva/{sva.name}"
    ext = extendable(tb)
    allowed_tb = f"tb_additions/{ext.name}" if ext is not None else None
    # a seeded copy the agent did not change is no answer: drop it
    for name, ref in ((allowed_sva, sva), (allowed_tb, ext)):
        f = out / name if name else None
        if f is not None and f.exists() and f.read_bytes().replace(b"\r\n", b"\n") == \
                (REPO / ref).read_bytes().replace(b"\r\n", b"\n"):
            f.unlink()
    written = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    if R.target_of(module)[0] in NO_SVA_TARGETS and allowed_sva in written:
        return [f"1. out/{allowed_sva}: {module}'s testbench ({R.target_of(module)[0]}) binds no checkers, so a "
                "checker is never run and kills nothing. Close the gap with stimulus and the testbench's own check "
                f"tasks in out/{allowed_tb}, and delete out/{allowed_sva}"], facts
    # 1. only allowed paths
    for w in written:
        if w not in (allowed_sva, allowed_tb, "pkg_request.md"):
            problems.append(f"1. wrote a path that is not allowed: out/{w}")
    if sha_tree("rtl-systemverilog", "sva", "tb") != before:      # 2
        problems.append("2. the repository's RTL, checkers or testbenches changed during the run")
    if problems:
        return problems, facts
    if allowed_sva not in written and allowed_tb not in written:
        return ["1. nothing was written: the files in out/ are still exact copies of the repository's (or missing). "
                "The mutants listed SURVIVE the files as they are now, so what is in ref/ does not close them - "
                "whatever you believe already covers them does not kill them in the simulator. Add the new checker "
                "(out/" + str(allowed_sva) + ") or the new stimulus (out/" + str(allowed_tb) + ") with Edit, "
                "inserting only, or answer `unclosable` / `needs_stimulus` with the reason"], facts
    # 3. the checker: the existing file with lines added in a marked closure section
    if allowed_sva in written:
        old, new = restore_unchanged((REPO / sva).read_text().splitlines(), (out / allowed_sva).read_text().splitlines())
        (out / allowed_sva).write_text("\n".join(new) + "\n")
        ops = difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
        added_at = {j for t, i1, i2, j1, j2 in ops if t in ("insert", "replace") for j in range(j1, j2)}
        added = [new[j] for j in sorted(added_at)]
        facts["sva_changed"] = sum(t in ("delete", "replace") for t, *_ in ops)
        lost = labels_of("\n".join(old)) - labels_of("\n".join(new))
        if lost:
            problems.append(f"3. the checker lost these assertions/covers/properties: {', '.join(sorted(lost))}. "
                            "Nothing may be removed or renamed: put them back exactly as they were")
        problems += escapes_in(f"out/{allowed_sva}", new, added_at)
        if not any(re.search(r"gap[\s_-]*closure", l, re.I) and "/" in l for l in added):
            problems.append(f"3. out/{allowed_sva}: no added comment says 'Gap closure'. Put one comment line, e.g. "
                            "`// Gap closure: groups 1 to 4 of the pwm_mask gap decisions`, directly above the first "
                            "block you add")
        facts["sva_diff"] = list(difflib.unified_diff(old, new, f"a/{sva}", f"b/{sva}", lineterm="", n=2))
        facts["new_labels"] = sorted(labels_of("\n".join(added)))
    if ext is not None and allowed_tb in written:
        old, new = restore_unchanged((REPO / ext).read_text().splitlines(), (out / allowed_tb).read_text().splitlines())
        (out / allowed_tb).write_text("\n".join(new) + "\n")
        ops = difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
        bad = [(i1, i2, j1, j2) for t, i1, i2, j1, j2 in ops if t in ("delete", "replace")]
        if bad:
            i1, i2, j1, j2 = bad[0]
            problems.append(
                f"3. out/{allowed_tb}: {len(bad)} place(s) change or remove original lines, first at original line "
                f"{i1 + 1}: original {old[i1:i2][:3]!r}, yours {new[j1:j2][:3]!r}. A testbench edit may only insert "
                "lines - put the original lines back exactly and add around them")
        tb_added = {j for t, i1, i2, j1, j2 in ops if t in ("insert", "replace") for j in range(j1, j2)}
        if ext.suffix == ".py":
            found, facts["new_tests"] = cocotb_rules(f"out/{allowed_tb}", new, tb_added)
            problems += found
        else:
            problems += escapes_in(f"out/{allowed_tb}", new, tb_added)
        facts["tb_diff"] = list(difflib.unified_diff(old, new, f"a/{ext}", f"b/{ext}", lineterm="", n=2))
    if (out / "pkg_request.md").exists():
        facts["pkg_request"] = (out / "pkg_request.md").read_text()
    if problems:
        return problems, facts
    # the repository's files may use CRLF (a Windows checkout): files go back
    # with the endings of the file they sit beside, so a diff shows only the
    # lines that were added
    for name, ref in ((allowed_sva, sva), (allowed_tb, ext)):
        if name in written and ref is not None:
            crlf = b"\r\n" in (REPO / ref).read_bytes()
            raw = (out / name).read_bytes().replace(b"\r\n", b"\n")
            (out / name).write_bytes(raw.replace(b"\n", b"\r\n") if crlf else raw)
    # 4. lint and 5. the testbench, on a scratch tree with the real RTL
    overlay(tree, agent, module, sva, tb)
    files = ([str(sva)] if allowed_sva in written else []) + \
            ([str(ext)] if allowed_tb in written and ext.suffix in (".sv", ".v") else [])
    if files:
        # the scratch tree sits inside the repository: without a ceiling, sv_lint's
        # git rev-parse finds the real repository and lints its checker, not this one
        lint = subprocess.run([sys.executable, "verif_automation/tools/lint/sv_lint.py", *files], cwd=tree,
                              capture_output=True, text=True,
                              env={**os.environ, "GIT_CEILING_DIRECTORIES": str(tree.parent)})
        facts["lint"] = (lint.stdout + lint.stderr).strip()[-1500:]
        if lint.returncode:
            # only the findings and the rules that fired, not the whole rule table
            hits = [l.strip() for l in (lint.stdout + lint.stderr).splitlines()
                    if re.search(r"\.sv:\d+:", l) or re.search(r"^\s*\w+\s+error\s+[1-9]", l)]
            problems.append("4. make lint refuses it:\n" + "\n".join(hits[:20] or [facts["lint"]]))
            return problems, facts
    status, secs, detail, covers = sim(module, tree, tree / "build" / "baseline")
    facts.update(baseline=status, baseline_detail=detail, covers=covers)
    if status != "survived":      # the unmutated design must pass
        problems.append(f"5. the testbench does not pass on the real RTL with the new files: {status}: {detail}\n"
                        + why_failed(tree / "build" / "baseline"))
    elif facts.get("new_tests"):  # every new cocotb test ran, and passed
        ran = cocotb_results(tree / "build" / "baseline")
        missing = [t for t in facts["new_tests"] if ran.get(t) != "passed"]
        if missing:
            problems.append("5. these new cocotb tests did not run and pass on the real RTL: " + ", ".join(
                f"{t} ({ran.get(t, 'not run')})" for t in missing))
    return problems, facts


def cocotb_results(build):

    """Purpose: Each cocotb test of a baseline run with its result (passed / failed / skipped)."""
    out = {}
    for f in build.glob("sv/*/results.xml"):
        try:
            for case in xml.etree.ElementTree.parse(f).getroot().iter("testcase"):
                bad = case.find("failure") is not None or case.find("error") is not None
                out[case.get("name", "?")] = "failed" if bad else "skipped" if case.find("skipped") is not None else "passed"
        except xml.etree.ElementTree.ParseError:
            pass
    return out


def why_failed(build):

    """
    Purpose: The lines that explain a failed build or run - Verilator's
             warnings and errors, and the testbench's failing lines - so the
             agent is told what to fix, not only that something failed.
    """
    out = []
    for name in ("build.log", "run.log"):
        for f in sorted(build.glob(f"sv/*/{name}")):
            keep = [l for l in f.read_text(errors="replace").splitlines()
                    if re.search(r"%Error|%Warning|FAIL|Error|assert", l)][:12]
            out += [f"{name}: {l.strip()[:220]}" for l in keep]
    text = "\n".join(out[:16])
    for warn, fix in HINTS.items():
        if warn in text:
            text += f"\nHOW TO FIX {warn}: {fix}"
    return text


def overlay(tree, agent, module, sva, tb=None):

    """Purpose: Put the agent's new file (and any edited checker) into the scratch tree."""
    out = agent / "out"
    if (out / "sva" / sva.name).exists():
        shutil.copy2(out / "sva" / sva.name, tree / sva)
    ext = extendable(tb)
    if ext is not None and (out / "tb_additions" / ext.name).exists():
        shutil.copy2(out / "tb_additions" / ext.name, tree / ext)


def sim(module, tree, build, rtl=None):

    """
    Purpose: Run the module's testbench from the scratch tree (its sim/,
             checkers and testbenches) against an RTL folder (default: the
             real one). Returns what run_mutation.run_target returns.
    """
    R.SIM = tree / "sim"
    target, top = R.target_of(module)
    return R.run_target(target, top, rtl or REPO / "rtl-systemverilog", build, SIM_TIMEOUT)


def latest(module, name=None):

    """Purpose: The scratch run folder of a module: the one named, else the newest."""
    runs = sorted((WORK / module).glob("*_close_gaps")) if (WORK / module).exists() else []
    if name:
        runs = [r for r in runs if r.name == name or r.name.startswith(name)]
    if not runs:
        sys.exit(f"{module}: no gap-closure run in {WORK / module}" + (f" named {name}" if name else ""))
    return runs[-1]


def do_run(args):

    """
    Purpose: Ask the agent for the checkers of each module's gap groups, gate
             them, keep the run record, and add the run to the module's record.
    """
    only = set(args.ids.split(",")) if args.ids else None
    keep = not args.no_record and not args.dry_run
    for module in args.modules.split(","):
        groups = gap_groups(module, only)
        if not groups:
            print(f"{module}: no live gap decisions in its record (make decide AS=gap) - nothing to close")
            continue
        stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
        run_dir = WORK / module / f"{stamp}_close_gaps"
        agent, tree, sva, tb = prepare(module, groups, run_dir)
        rec_dir = run_dir / "record"
        (rec_dir / "attempts").mkdir(parents=True)
        write_settings(agent / "settings.json", agent, REPO)
        cmd = agent_command(args.model, args.effort, agent / "settings.json")
        (rec_dir / "command.txt").write_text(" ".join(c if " " not in c and "{" not in c else repr(c) for c in cmd)
                                             + f"   < attempts/NN_prompt.txt   (run in {agent})\n")
        if args.dry_run:
            (rec_dir / "attempts" / "01_prompt.txt").write_text(prompt_for(module, groups, []))
            print(f"{module}: {len(groups)} gap groups; dry run - prompt and command in {rec_dir}")
            continue
        before = sha_tree("rtl-systemverilog", "sva", "tb")
        failures, facts, answer, models, spend = [], {}, None, set(), []
        for attempt in range(1, MAX_ATTEMPTS + 1):
            seed_out(module, agent, sva, tb)
            prompt = prompt_for(module, groups, failures)
            (rec_dir / "attempts" / f"{attempt:02d}_prompt.txt").write_text(prompt)
            print(f"{module}: asking for checkers for {len(groups)} gap groups (attempt {attempt}) ...", flush=True)
            try:
                p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=agent, timeout=3600)
            except FileNotFoundError:
                sys.exit(f"'{T.CLAUDE}' not found - install Claude Code and log in, or set CLAUDE=/path/to/claude")
            except subprocess.TimeoutExpired:
                failures = ["no answer within an hour"]
                continue
            (rec_dir / "attempts" / f"{attempt:02d}_response.json").write_text(p.stdout)
            result = T.read_response(p.stdout)
            models |= set(((result or {}).get("modelUsage") or {}).keys())
            u = (result or {}).get("usage") or {}
            spend.append({"attempt": attempt, "turns": (result or {}).get("num_turns"),
                          "cost_usd": round((result or {}).get("total_cost_usd") or 0, 3),
                          "tokens_in": sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                                 "cache_read_input_tokens")),
                          "tokens_out": u.get("output_tokens", 0)})
            answer = T.structured(result) if result and not result.get("is_error") else None
            if answer is None:
                failures = ["no structured answer: " + " ".join((p.stdout + p.stderr).split())[-200:]]
                if any(w in (p.stdout + p.stderr).lower() for w in ("usage limit", "rate limit", "not logged in")):
                    break
                continue
            failures, facts = gate(module, agent, tree, sva, before, tb)
            (rec_dir / "attempts" / f"{attempt:02d}_gate.json").write_text(
                json.dumps({"problems": failures, "facts": facts}, indent=1) + "\n")
            print("    gate: " + ("passed" if not failures else f"{len(failures)} problem(s)"), flush=True)
            for f in failures:
                print("      - " + "\n        ".join(f.splitlines()[:6]), flush=True)
            if not failures:
                break
        facts["spend"] = spend
        passed = answer is not None and not failures
        groups_out = (answer or {}).get("groups", [])
        summary = finish(module, run_dir, rec_dir, agent, groups, groups_out, answer, facts, failures, passed, models)
        if keep:
            header = {"date": datetime.date.today().isoformat(), "commit": _commit(), "task": "close_gaps",
                      "agent": "Claude Code (claude -p), writes only out/ in a scratch folder", "models": sorted(models)}
            dest = T.save_evidence(rec_dir, header,
                                   f"that module's checker and testbench, the shared checker helpers, "
                                   f"{len(groups)} gap groups of `{module}`; no RTL",
                                   f"{sum(g['outcome'] in WRITTEN for g in groups_out)} groups with new files, "
                                   f"{sum(g['outcome'] == 'needs_stimulus' for g in groups_out)} needing stimulus; "
                                   f"files in scratch run {run_dir.name}",
                                   "deterministic: only allowed paths written, repository unchanged, no escape "
                                   "constructs, an edit only adds, lint clean, testbench passes on the real RTL; "
                                   "closure itself is judged by make close_mutate and make mutate")
            _copy_outputs(agent, dest)
            st = json.loads((run_dir / "state.json").read_text())
            st["evidence"] = str(dest)
            (run_dir / "state.json").write_text(json.dumps(st, indent=1) + "\n")
            rec = REC.load(module)
            REC.new_run(rec, "closure", scratch_run=run_dir.name, groups=len(groups), models=sorted(models),
                        written=sum(g["outcome"] in WRITTEN for g in groups_out),
                        needs_stimulus=sum(g["outcome"] == "needs_stimulus" for g in groups_out),
                        gate_passed=passed, problems=failures, run_record=f"ai_runs/{dest.name}")
            REC.save(rec)
        print(summary)


def _commit():

    """Purpose: The short commit id of the repository's HEAD."""
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True,
                          text=True).stdout.strip() or "unknown"


def _copy_outputs(agent, dest):

    """Purpose: Keep the agent's files in the evidence folder beside the prompts and answers."""
    shutil.copytree(agent / "out", dest / "out", dirs_exist_ok=True)
    shutil.copy2(agent / "gaps.json", dest / "gaps.json")


def finish(module, run_dir, rec_dir, agent, groups, groups_out, answer, facts, failures, passed, models):

    """
    Purpose: Write the run's summary.md and the state file the later steps
             read. Returns the text to print.
    """
    lines = [f"# Gap closure for `{module}` - {datetime.date.today().isoformat()} - commit {_commit()}", "",
             f"Scratch run: `{run_dir.name}`. Models: {', '.join(sorted(models)) or 'not reported'}. "
             f"Gate: **{'passed' if passed else 'FAILED'}**.", "",
             "| Group | Mutants | Outcome | Checks |", "|---|---|---|---|"]
    by = {g["group"]: g for g in groups_out}
    for g in groups:
        o = by.get(g["group"], {})
        lines.append(f"| {g['group']} | {', '.join(m['id'] for m in g['mutants'])} | {o.get('outcome', 'no answer')} | "
                     f"{', '.join(o.get('checks', [])) or '-'} |")
    for g in groups_out:
        lines += ["", f"- group {g['group']}: {g['approach']}" + (f" Stimulus needed: {g['stimulus_needed']}"
                                                                   if g.get("stimulus_needed") else "")]
    if facts.get("sva_changed"):
        lines += ["", f"## The checker changes {facts['sva_changed']} existing place(s) - needs `APPROVE_EDITS=1` to promote", ""]
        lines += [f"- `{e['file']}`: {e['why']}" for e in (answer or {}).get("edits_to_existing", [])]
    if facts.get("sva_diff"):
        lines += ["", "## Checker additions", "", "```diff", *facts["sva_diff"], "```"]
    if facts.get("tb_diff"):
        lines += ["", "## Testbench additions - need `APPROVE_EDITS=1` to promote", "", "```diff",
                  *facts["tb_diff"], "```"]
    if answer and (answer.get("pkg_request") or facts.get("pkg_request")):
        lines += ["", "## Request for a sva_pkg helper - nothing was changed, the designer decides", "",
                  answer.get("pkg_request") or facts["pkg_request"]]
    if answer and answer.get("note"):
        lines += ["", f"Agent's note: {answer['note']}"]
    if failures:
        lines += ["", "## Gate failures", ""] + [f"- {f}" for f in failures]
    if facts.get("spend"):
        lines += ["", "Agent use (API-equivalent cost, a subscription is not billed per token): " + "; ".join(
            f"attempt {x['attempt']}: {x['turns']} turns, {x['tokens_in']} in / {x['tokens_out']} out, "
            f"${x['cost_usd']}" for x in facts["spend"])]
    if facts.get("covers") is not None:
        lines += ["", f"Testbench on the real RTL with the new checkers: {facts.get('baseline')}, "
                      f"{facts['covers']} SVA covers hit."]
    (rec_dir / "summary.md").write_text("\n".join(lines) + "\n")
    (run_dir / "state.json").write_text(json.dumps(
        {"module": module, "groups": groups, "gate_passed": passed, "facts": {k: v for k, v in facts.items()
         if k not in ("sva_diff", "tb_diff")}, "needs_approval": bool(facts.get("sva_changed") or facts.get("tb_diff")), "mutated": False}, indent=1) + "\n")
    by = {g["group"]: g.get("outcome", "no answer") for g in groups_out}
    table = lines[:4] + ["| Group | Mutants | Outcome |", "|---|---:|---|"] + [
        f"| {g['group']} | {len(g['mutants'])} | {by.get(g['group'], 'no answer')} |" for g in groups]
    nxt = (f"next: make close_show MODULE={module}  then  make close_mutate MODULE={module}" if passed else
           f"the gate failed: the problems are in {rec_dir / 'summary.md'} (Gate failures). Run make close_gaps again, "
           f"or fix the files in {agent / 'out'} by hand and run make close_recheck MODULE={module}")
    return "\n".join(table) + f"\nrun record: {rec_dir}\n{nxt}"


def do_mutate(args):

    """
    Purpose: Run each gap mutant of the run against the testbench with the
             new checkers bound (the scratch tree). A mutant the checkers
             kill is closed in scratch; one still alive is open. The result
             is added to the run's evidence and to the module's record.
    """
    module = args.modules
    run_dir = latest(module, args.run)
    state = json.loads((run_dir / "state.json").read_text())
    if not state["gate_passed"]:
        sys.exit(f"the gate failed for {run_dir.name}: nothing to run (see {run_dir / 'record' / 'summary.md'})")
    ids = [m["id"] for g in state["groups"] for m in g["mutants"]]
    wanted = {m.id: m for m in R.all_mutants() if m.id in ids}
    missing = [i for i in ids if i not in wanted]
    if missing:
        sys.exit("mutants no longer match the RTL: " + ", ".join(missing))
    R.SIM = run_dir / "tree" / "sim"
    R.RUN["covers"] = {}
    work = run_dir / "mutants"
    print(f"{module}: running {len(ids)} gap mutants against the new checkers ...", flush=True)
    # each result is saved as it finishes, so a restart loses only the mutants in flight
    saved = run_dir / "mutant_results"
    saved.mkdir(exist_ok=True)

    def one(i):
        f = saved / (i + ".pkl")
        if f.exists():
            return i, pickle.loads(f.read_bytes())
        r = R.run_one(wanted[i], work, SIM_TIMEOUT, False)
        if r[0] in ("killed", "survived"):
            f.write_bytes(pickle.dumps(r))
        return i, r

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs or 2) as pool:
        results = list(pool.map(one, ids))
    killed = [i for i, (st, *_ ) in results if st == "killed"]
    alive = [i for i, (st, *_ ) in results if st != "killed"]
    rows = ["| Mutant | Result | Detail |", "|---|---|---|"] + [
        f"| {i} | {st} | {str(detail)[:150]} |" for i, (st, _, detail, _) in results]
    text = "\n".join([f"# Gap mutants against the new checkers (scratch) - {module} - {run_dir.name}", "",
                      f"Closed in scratch: {len(killed)}; still alive: {len(alive)}", ""] + rows) + "\n"
    (run_dir / "record" / "close_mutate.md").write_text(text)
    state["mutated"], state["killed"], state["alive"] = True, killed, alive
    (run_dir / "state.json").write_text(json.dumps(state, indent=1) + "\n")
    print(text)
    if not args.no_record:
        if state.get("evidence") and pathlib.Path(state["evidence"]).exists():
            shutil.copy2(run_dir / "record" / "close_mutate.md", pathlib.Path(state["evidence"]) / "close_mutate.md")
        rec = REC.load(module)
        REC.new_run(rec, "closure_mutate", scratch_run=run_dir.name, killed=killed, alive=alive)
        REC.save(rec)
    print(f"next: make close_show MODULE={module}, then make close_promote MODULE={module}")


def do_recheck(args):

    """
    Purpose: Run the gate again on a scratch run's out/ folder, with no AI
             call - after the designer has fixed a file by hand, or after the
             gate itself changed. The run's state is updated and the
             mutation step must be run again.
    """
    module = args.modules
    run_dir = latest(module, args.run)
    state = json.loads((run_dir / "state.json").read_text())
    agent, tree, sva, tb = prepare_tree(module, run_dir)
    problems, facts = gate(module, agent, tree, sva, sha_tree("rtl-systemverilog", "sva", "tb"), tb)
    state.update(gate_passed=not problems, mutated=False,
                 needs_approval=bool(facts.get("sva_changed") or facts.get("tb_diff")), facts={k: v for k, v in facts.items()
                                                                if k not in ("sva_diff", "tb_diff")})
    (run_dir / "state.json").write_text(json.dumps(state, indent=1) + "\n")
    print("gate: " + ("passed" if not problems else "FAILED"))
    for x in problems:
        print(f"  - {x}")
    if not problems:
        print(f"next: make close_mutate MODULE={module} RUN={run_dir.name}")


def do_load(args):

    """
    Purpose: Rebuild a scratch run from a run kept in evidence/ai_runs/ - its
             gap groups and the files the agent wrote - with no AI call, so a
             run made on another machine can be gated, mutated and promoted
             here. The gate runs at once (close_recheck).
    """
    module = args.modules
    ev = REPO / "verif_automation" / "evidence" / "ai_runs" / args.source
    if not (ev / "out").is_dir() or not (ev / "gaps.json").exists():
        sys.exit(f"{ev} holds no closure run (out/ and gaps.json)")
    groups = json.loads((ev / "gaps.json").read_text())
    if any(m["id"].split(".")[0] != module for g in groups for m in g["mutants"]):
        sys.exit(f"{ev.name} is not a run for {module}")
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    run_dir = WORK / module / f"{stamp}_close_gaps"
    agent, _, _, _ = prepare(module, groups, run_dir)
    shutil.copytree(ev / "out", agent / "out", dirs_exist_ok=True)
    (run_dir / "record").mkdir(parents=True, exist_ok=True)
    for f in ("summary.md",):
        if (ev / f).exists():
            shutil.copy2(ev / f, run_dir / "record" / f)
    (run_dir / "state.json").write_text(json.dumps({"module": module, "groups": groups, "gate_passed": False,
                                                    "loaded_from": f"ai_runs/{ev.name}", "mutated": False},
                                                   indent=1) + "\n")
    print(f"loaded {ev.name} into {run_dir.name}")
    args.run = run_dir.name
    do_recheck(args)


def do_show(args):

    """Purpose: Print the run's summary and the new checker, for the designer to read."""
    run_dir = latest(args.modules, args.run)
    if (run_dir / "record" / "summary.md").exists():
        print((run_dir / "record" / "summary.md").read_text())
    if (run_dir / "record" / "close_mutate.md").exists():
        print((run_dir / "record" / "close_mutate.md").read_text())
    for f in sorted((run_dir / "agent" / "out").rglob("*")):
        if f.is_file():
            print(f"----- out/{f.relative_to(run_dir / 'agent' / 'out')} -----")
            print(f.read_text())


def do_promote(args):

    """
    Purpose: The designer's step: copy the new checker file  from the scratch run into
             sva/. Refuses unless the gate and the scratch mutation passed
             and the target file does not exist. Commits nothing.
    """
    module = args.modules
    run_dir = latest(module, args.run)
    state = json.loads((run_dir / "state.json").read_text())
    if not state["gate_passed"] or not state.get("mutated"):
        sys.exit("promote needs a run that passed the gate and went through make close_mutate")
    sva, tb = module_files(module)
    out = run_dir / "agent" / "out"
    ext = extendable(tb)
    edit = out / "sva" / sva.name
    add = out / "tb_additions" / ext.name if ext is not None else None
    touched = [(e, t) for e, t in ((edit, sva), (add, ext)) if e is not None and e.exists()]
    if state.get("needs_approval") and not args.approve_edits:
        sys.exit("the run changes existing lines or the testbench (" + ", ".join(str(t) for _, t in touched) +
                 "; see make close_show). Read the diff, then promote with APPROVE_EDITS=1")
    files = []
    for e, t in touched:
        shutil.copy2(e, REPO / t)
        files.append(str(t))
    rec = REC.load(module)
    REC.new_run(rec, "closure_promote", scratch_run=run_dir.name, files=files)
    REC.save(rec)
    print("promoted: " + ", ".join(files))
    ids = state.get("killed") or [m["id"] for g in state["groups"] for m in g["mutants"]]
    if not state.get("killed"):
        print("warning: no gap mutant was killed in scratch")
    print(f"now verify on the real tree: make mutate MODULE={module} IDS={','.join(ids)}")
    print("nothing is committed; review with git diff, then decide with make decide")


def main():

    """Purpose: The four steps of the flow."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    for name in ("run", "load", "recheck", "mutate", "show", "promote"):
        s = sub.add_parser(name)
        s.add_argument("--modules", required=True, help="the module")
        s.add_argument("--run", help="a scratch run's name (default: the newest)")
        s.add_argument("--no-record", action="store_true")
        if name == "run":
            s.add_argument("--ids", help="close only these mutants")
            s.add_argument("--model")
            s.add_argument("--effort", choices=T.EFFORTS)
            s.add_argument("--dry-run", action="store_true")
        if name == "load":
            s.add_argument("--from", dest="source", required=True, help="the run's folder in evidence/ai_runs/")
        if name == "mutate":
            s.add_argument("--jobs", type=int)
        if name == "promote":
            s.add_argument("--approve-edits", action="store_true")
    args = ap.parse_args()
    {"run": do_run, "load": do_load, "recheck": do_recheck, "mutate": do_mutate, "show": do_show, "promote": do_promote}[args.step](args)


if __name__ == "__main__":
    main()
