#!/usr/bin/env python3
#
# Filename:         mine_traces.py
#
# File Description: The AI step that judges a module's trace-mined candidate
#                   invariants (make mine, tools/trace_mining/) and turns the
#                   ones the module promises into checker properties. The
#                   agent reads the candidates beside the module's contract,
#                   its checker, testbench and RTL, and gives every candidate
#                   one verdict - intended, already_checked, coincidence or
#                   looks_wrong - with the reason, and for each intended one
#                   the property text. It writes no file: the script renders
#                   the properties into a copy of the checker, in a scratch
#                   folder, and a deterministic gate decides which are kept.
#                   Nothing in the repository changes until the designer
#                   promotes the result.
#
#                   The flow, one command per step (each is a make target):
#                     run      make mine_traces          the agent judges the
#                                                        candidates; the gate
#                                                        checks each property
#                     recheck  make mine_traces_recheck  the gate again on the
#                                                        kept answer, no AI
#                     show     make mine_traces_show     the summary and the
#                                                        new section
#                     promote  make mine_traces_promote  the designer copies the
#                                                        result into sva/
#
#                   It is built on close_gaps.py and expand_checkers.py and
#                   uses their pieces: the scratch tree, the agent command
#                   (named by the same environment variable as for every AI
#                   step, see triage_mutants.py), the contract check, the
#                   escape check, lint and the testbench run with its
#                   per-label cover counts.
#
#                   The miner also lists anomalies: near-rules that held on a
#                   large support but broke a few times, each break with a
#                   window of the signals around it. The agent gives each
#                   anomaly one verdict too - legal_corner_case (the rule is
#                   too strong; it may give the weaker property that holds),
#                   unchecked_property (the break shows a promise nothing
#                   checks; it gives that property) or bug_candidate (the
#                   break looks like a fault; listed with its window for
#                   human review, never acted on). An intended candidate the
#                   checker cannot see as drafted may be restated over the
#                   checker's own ports and $past. Every property, from a
#                   candidate or an anomaly, goes through the same gate.
#
#                   What the agent sees: the module's candidates and
#                   anomalies (candidates.json and .md), the trace-quality
#                   report (quality.md), the trace-mining README, its
#                   contract, its checker and the shared checker helpers,
#                   its testbench, and a read-only copy of its RTL file. It
#                   has the read tools only.
#
#                   The gate (deterministic, run after the agent answers):
#                     1. the repository's RTL, checkers and testbenches did
#                        not change during the run
#                     2. the answer judges every candidate and every anomaly
#                        exactly once, with a known verdict and a reason; an
#                        already_checked candidate names existing assertion
#                        labels; an intended candidate the checker can express
#                        gives a name, property, cover, message and purpose,
#                        an intended one it cannot may give all five (a
#                        restatement) or none, every other candidate leaves
#                        them empty; an unchecked_property anomaly gives all
#                        five, a legal_corner_case all five or none, a
#                        bug_candidate none; labels in existing are the
#                        checker's own
#                   A failed step 2 gives the agent another attempt, shown the
#                   failures (MAX_ATTEMPTS in all). Then, per property - a
#                   property that fails is dropped and listed, the rest go on:
#                     3. its labels p_/a_/c_<name> are new; the property and
#                        cover are one expression each, with no semicolon,
#                        clocking, disable iff or escape construct, naming
#                        only the checker's own ports, parameters and local
#                        signals and the allowed system functions; one that
#                        spans two edges reads $past(rst_n) (when the module
#                        has a reset - a module with none, reset_sync, has no
#                        rst_n to read, and lint P4 in step 4 judges its
#                        guard, an out-of-reset helper); its text, with
#                        whitespace, parentheses and the $past(rst_n) guard
#                        ignored, is no existing property's body and no other
#                        kept property's
#                     4. the checker with the kept groups, in their own
#                        Trace-mined checkers section below every existing
#                        line, passes make lint - a group a finding points at
#                        is dropped
#                     5. the module's testbench passes on the real RTL with it
#                        bound - verdict PASS, from result.tsv; a group whose
#                        assertion fails, or that does not build, is dropped
#                     6. per label, against a run of the unchanged checker
#                        taken first: every kept cover is hit, no cover hit
#                        before drops to zero, and the assertions armed rise
#                        by exactly the number kept
#                   Steps 4 to 6 repeat until no group is dropped.
#                   With --mutants, the module's surviving mutants (the
#                   mutation record's survivors) are then run against the
#                   new checker and each kill is recorded with the
#                   assertions that made it.
#
#                   coincidence candidates are listed in the summary as
#                   test-weakness notes, looks_wrong candidates and
#                   bug_candidate anomalies as bug candidates for human review
#                   (an anomaly with the window of each of its breaks); none
#                   of them is acted on.
#
#                   Usage: mine_traces.py run     --modules m [--model N] [--effort E]
#                                                 [--mutants] [--dry-run] [--no-record]
#                          mine_traces.py recheck --modules m [--run NAME] [--mutants]
#                          mine_traces.py show    --modules m [--run NAME]
#                          mine_traces.py promote --modules m [--run NAME]
#
# Global variables: REPO, TASK, WORK, MINED, MAX_ATTEMPTS, VERDICTS, BANNER,
#                   SECTION_TITLE, SYSFUNCS, SV_WORDS, NAME, SPANS - see below
#                   Since also: SUITE_TIMEOUT

import argparse
import datetime
import difflib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import textwrap

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import close_gaps as C  # noqa: E402
import expand_checkers as E  # noqa: E402

R, T, REC = C.R, C.T, C.REC
sys.path.insert(0, str(C.REPO / "verif_automation" / "tools" / "trace_mining"))
import mine as MINE  # noqa: E402
import capture as CAPTURE  # noqa: E402

# REPO: the repository root
REPO = C.REPO
# TASK: the task folder - rules, instructions and output schema
TASK = HERE.parent / "tasks" / "mine_traces"
# WORK: where the scratch workspaces go, in build/ which git ignores:
#       WORK/<module>/<run>/{agent,tree,record,mutants}
WORK = REPO / "verif_automation" / "build" / "mine_traces"
# MINED: where make mine writes each module's candidates.json and .md
MINED = MINE.OUT
# MAX_ATTEMPTS: requests per run - the first, and one more if the answer itself is refused
MAX_ATTEMPTS = 2
# VERDICTS: the verdicts a candidate may get
VERDICTS = ("intended", "already_checked", "coincidence", "looks_wrong")
# ANOMALY_VERDICTS: the verdicts an anomaly may get
ANOMALY_VERDICTS = ("legal_corner_case", "unchecked_property", "bug_candidate")
# FIELDS: what a property is given as
FIELDS = ("name", "property", "cover", "message", "purpose")
# BANNER: the title line of the banner that opens the added section
BANNER = re.compile(r"^\s*Section:\s*trace[\s_-]*mined\s+checkers\b", re.I)
# SECTION_TITLE: the title written on that line
SECTION_TITLE = "Section: TRACE-MINED CHECKERS"
# SYSFUNCS: the system functions a mined property may call
SYSFUNCS = {"past", "stable", "changed", "rose", "fell", "onehot", "onehot0", "countones"}
# SV_WORDS: property operators written as words, allowed beside the checker's names
SV_WORDS = {"not", "and", "or", "until", "s_until", "until_with", "throughout", "within", "intersect", "iff",
            "implies"}
# NAME: a group's name, giving p_/a_/c_<name>
NAME = re.compile(r"^[a-z][a-z0-9_]{2,60}$")
# SPANS: what makes a property span two edges (lint P4)
SPANS = re.compile(r"\$(?:past|stable|changed|rose|fell)\b|\|=>|##")
# SUITE_TIMEOUT: since: seconds one testbench run of the gate may take, for a module whose suite outlasts
#                close_gaps' SIM_TIMEOUT - pmic_top's whole-supervisor cocotb suite (tb_top_cocotb) runs
#                about 100 minutes, and the gate runs it twice; any other module keeps SIM_TIMEOUT
SUITE_TIMEOUT = {"pmic_top": 4 * 3600}


def gate_target(module):

    """
    Purpose: Since: the testbench the gate runs for a module whose own sim
             target binds no checker (pmic_top's tb_top, the plain-Verilog
             integration testbench): the cocotb suite its traces were mined
             from (capture.py's COCOTB, tb_top_cocotb for pmic_top), when the
             mutation tool knows that suite as a testbench of the module
             (run_mutation's EXTRA_TARGETS) and the suite's build binds the
             module's checker (sva/bind_sva.sv, which the suite compiles) -
             the same override CLOSE_TARGET=tb_top_cocotb gives. A target set
             already (CLOSE_TARGET) is left as it is. Returns the target the
             gate will run.
    """
    target = R.target_of(module)[0]
    suite = CAPTURE.COCOTB.get(module)
    if target not in C.NO_SVA_TARGETS or suite not in R.EXTRA_TARGETS:
        return target
    bind = re.sub(r"/\*.*?\*/|//[^\n]*", " ", (REPO / "sva" / "bind_sva.sv").read_text(errors="replace"), flags=re.S)
    if not re.search(rf"\bbind\s+{re.escape(module)}\s+{re.escape(module)}_sva\b", bind):
        return target
    R.OVERRIDE[module] = (suite, R.EXTRA_TARGETS[suite])
    print(f"{module}: its sim target {target} binds no checker; the gate runs its cocotb suite ({suite}), whose "
          f"build binds {module}_sva - the suite its traces were mined from", flush=True)
    return suite


def candidates_of(module, rtl):

    """
    Purpose: The module's candidates from make mine, refused when the RTL file
             or the checker changed since the traces were taken, or carries an
             uncommitted change - candidates mined from an older design would
             have the agent judge what the module used to do. Returns (folder,
             record).
    """
    d = MINED / module
    f = d / "candidates.json"
    if not f.exists():
        sys.exit(f"{module}: no candidates in {f.relative_to(REPO)} - run make mine MODULE={module} first")
    rec = json.loads(f.read_text())
    paths = [rtl, rec.get("checker") or str(C.module_files(module)[0])]
    moved = subprocess.run(["git", "diff", "--name-only", rec.get("commit", "HEAD"), "HEAD", "--", *paths],
                           cwd=REPO, capture_output=True, text=True)
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *paths], cwd=REPO, capture_output=True,
                           text=True).stdout.strip()
    if moved.returncode or moved.stdout.strip() or dirty:
        sys.exit(f"{module}: {' and '.join(paths)} changed since the candidates were mined at "
                 f"{rec.get('commit')} - run make mine MODULE={module} again")
    return d, rec


def write_settings(path, agent):

    """
    Purpose: The permission settings for one run: read the workspace and
             nothing else - no writes, no shell, no network, not the scratch
             tree, not the repository's folders (the workspace sits inside the
             repository's ignored build/ folder, so they are denied by name).
    """
    path.write_text(json.dumps({"permissions": {"defaultMode": "dontAsk",
        "allow": ["Read(./**)", "Grep(./**)", "Glob(./**)"],
        "deny": ["Edit", "Write", "NotebookEdit", "Bash", "WebFetch", "WebSearch", "Agent", "mcp__*",
                 f"Read(/{agent.parent / 'tree'}/**)", f"Read(/{agent.parent / 'mutants'}/**)",
                 *[f"Read(/{REPO / d}/**)" for d in C.PROTECTED]]}}, indent=1))


def prepare(module, run_dir, contract, crec, mined):

    """
    Purpose: Build the run's folders: agent/ref/ (what the agent reads - the
             candidates, the trace-mining README, the contract, the checker
             and shared helpers, the testbench, the RTL file, the lint rules)
             and tree/ (a scratch copy of the repository parts a testbench run
             needs). Returns (agent, tree, checker, RTL file).
    """
    sva, tb = C.module_files(module)
    agent = run_dir / "agent"
    ref = agent / "ref"
    for d in ("sva", "tb", "contract", "rtl"):
        (ref / d).mkdir(parents=True, exist_ok=True)
    for name in ("candidates.json", "candidates.md", "quality.md"):
        if (mined / name).exists():
            shutil.copy2(mined / name, ref / name)
    shutil.copy2(MINE.HERE / "README.md", ref / "trace_mining_README.md")
    shutil.copy2(REPO / sva, ref / "sva" / sva.name)
    for f in C.FILES_SHARED:
        shutil.copy2(REPO / f, ref / "sva" / pathlib.Path(f).name)
    if (REPO / tb).is_dir():
        shutil.copytree(REPO / tb, ref / "tb" / tb.name, dirs_exist_ok=True)
    else:
        shutil.copy2(REPO / tb, ref / "tb" / tb.name)
    rtl = pathlib.Path(crec["file"])
    shutil.copy2(REPO / rtl, ref / "rtl" / rtl.name)
    shutil.copy2(REPO / "verif_automation" / "tools" / "lint" / "RULES.md", ref / "lint_RULES.md")
    for name in (contract.name, contract.with_suffix(".md").name, "pmic_types_pkg.md"):
        if (contract.parent / name).exists():
            shutil.copy2(contract.parent / name, ref / "contract" / name)
    return agent, C.prepare_tree(module, run_dir)[1], sva, rtl


def agent_command(model, effort, settings):

    """
    Purpose: The agent command for one request: the same as the other AI
             steps (triage_mutants.command, whose environment variable names
             the command) - read tools only - with this task's schema and this
             run's own settings file.
    """
    cmd = T.command(model, TASK, effort)
    cmd[cmd.index("--settings") + 1] = str(settings)
    return cmd


def prompt_for(module, agent, sva, rtl, failures):

    """
    Purpose: The prompt: the rules, the task with the candidate table filled
             in, and - on a later attempt - what the gate refused.
    """
    table = (agent / "ref" / "candidates.md").read_text()
    text = ((TASK / "RULES.md").read_text() + "\n---\n\n"
            + (TASK / "TASK.md").read_text().replace("{candidates}", table).replace("{checker}", sva.name)
            .replace("{rtl}", rtl.name).replace("<module>", module))
    if failures:
        text += ("\n## The previous answer was refused\n\nGive the whole answer again with these fixed:\n\n"
                 + "\n".join(f"- {f}" for f in failures) + "\n")
    return text


def balanced(text, at):

    """Purpose: The index just past the parenthesis that closes the one at text[at], or -1."""
    depth = 0
    for i in range(at, len(text)):
        depth += {"(": 1, ")": -1}.get(text[i], 0)
        if depth == 0:
            return i + 1
    return -1


def strip_clocking(body):

    """Purpose: A property body without its leading clocking event and disable iff."""
    body = body.strip()
    for rx in (r"@\s*\(", r"disable\s+iff\s*\("):
        m = re.match(rx, body)
        if m:
            end = balanced(body, m.end() - 1)
            body = body[end:].strip() if end > 0 else body
    return body


def norm(expr):

    """
    Purpose: A property's text for the duplicate check: no whitespace, no
             parentheses, and no $past(rst_n) guard, so the same rule written
             with other spacing or bracketing, or with and without the guard,
             compares equal.
    """
    e = re.sub(r"\$past\s*\(\s*rst_n\s*\)\s*&&", "", expr)
    return re.sub(r"[\s()]", "", e)


def existing_bodies(text):

    """
    Purpose: The bodies of the checker's properties and of its inline
             assertions, by label, without clocking or disable iff.
    """
    code = E.code_only(text)
    out = {}
    for m in re.finditer(r"\bproperty\s+(\w+)\s*;(.*?)\bendproperty\b", code, re.S):
        out[m.group(1)] = strip_clocking(m.group(2).strip().rstrip(";"))
    for m in re.finditer(r"\b(\w+)\s*:\s*assert\s+property\s*\(", code):
        end = balanced(code, m.end() - 1)
        inner = code[m.end():end - 1].strip() if end > 0 else ""
        if inner and not re.fullmatch(r"\w+", inner):
            out[m.group(1)] = strip_clocking(inner)
    return out


def names_of(module, text):

    """
    Purpose: The names a mined property may use: the checker's ports,
             parameters and localparams, the signals it declares, and its
             genvars and package names.
    """
    cv = MINE.checker_view(module)
    code = E.code_only(text)
    names = set(cv["ports"]) | set(cv.get("params_declared") or []) | set(cv["locals"])
    names |= set(re.findall(r"\b(?:localparam|parameter)\b[^=;]*?\b(\w+)\s*=", code))
    for m in re.finditer(r"^\s*(?:logic|bit|int|integer|wire|reg|byte|genvar)\b([^;=]*)[;=]", code, re.M):
        names |= set(re.findall(r"(\w+)\s*(?:\[[^\]]*\]\s*)*(?:,|$)", re.sub(r"\[[^\]]*\]", "", m.group(1))))
    names |= set(re.findall(r"\b(\w+)::", code))
    # Since: the names of every package the checker imports with a wildcard (import pmic_types_pkg::*)
    names |= set(cv.get("imported") or {})
    return {n for n in names if n and not n[0].isdigit()}


def check_answer(answer, cands, old_text, anoms=()):

    """
    Purpose: Gate step 2: the answer as a whole - every candidate and every
             anomaly judged once, with a known verdict and a reason, the
             fields each verdict needs and no others. Returns the problems.
    """
    problems = []
    asserts = E.labels(old_text, E.ASSERT_LABEL)
    for kind, rows, verdicts in (("candidate", cands, VERDICTS), ("anomaly", anoms, ANOMALY_VERDICTS)):
        got = (answer or {}).get("candidates" if kind == "candidate" else "anomalies") or []
        ids = [c.get("id") for c in got]
        want = [c["id"] for c in rows]
        for i in sorted({i for i in ids if ids.count(i) > 1}):
            problems.append(f"2. {kind} {i} is judged more than once")
        for i in [i for i in want if i not in ids]:
            problems.append(f"2. {kind} {i} is not judged: give every {kind} one verdict")
        for i in [i for i in ids if i not in want]:
            problems.append(f"2. {i} is not {'a candidate' if kind == 'candidate' else 'an anomaly'} of this run")
        by_id = {c["id"]: c for c in rows}
        for c in got:
            i, v = c.get("id"), c.get("verdict")
            if v not in verdicts:
                problems.append(f"2. {kind} {i}: verdict `{v}` is not one of {', '.join(verdicts)}")
                continue
            if not str(c.get("reason", "")).strip():
                problems.append(f"2. {kind} {i}: no reason")
            if v == "already_checked" and not c.get("existing"):
                problems.append(f"2. candidate {i} is `already_checked` but names no existing assertion")
            bad = [x for x in c.get("existing") or [] if x not in asserts]
            if bad:
                problems.append(f"2. {kind} {i} cites {', '.join(bad)}, which are not assertion labels of the "
                                "checker (cite the a_ labels)")
            fields = [k for k in FIELDS if str(c.get(k, "")).strip()]
            missing = [k for k in FIELDS if k not in fields]
            expressible = (by_id.get(i) or {}).get("expressible")
            if kind == "candidate":
                need = v == "intended" and expressible
                may = v == "intended" and not expressible
            else:
                need = v == "unchecked_property"
                may = v == "legal_corner_case"
            if need and missing:
                problems.append(f"2. {kind} {i} is `{v}`{' and expressible' if kind == 'candidate' else ''} but "
                                f"gives no {', '.join(missing)}")
            elif may and fields and missing:
                problems.append(f"2. {kind} {i} is `{v}` and gives {', '.join(fields)} but no {', '.join(missing)}: "
                                "give all five for a restated or weaker property, or none")
            elif not need and not may and fields:
                problems.append(f"2. {kind} {i} is `{v}` but gives {', '.join(fields)}: "
                                + ("only an intended candidate gets a property" if kind == "candidate" else
                                   "a bug candidate gets no property"))
    return problems


def check_property(c, allowed, old_text, bodies, taken, reset=None):

    """
    Purpose: Gate step 3 for one intended candidate: its labels, its two
             expressions, the names they use, the reset guard and the
             duplicate check. Returns the reasons it is refused (empty when
             it is kept). reset is the module's reset as {"port", "active"}
             in the checker's names, or None for a module with no reset -
             then no $past guard is asked for (there is no reset to read),
             and lint P4 in step 4 judges the property's guard.
    """
    out = []
    name = c["name"].strip()
    if name.startswith(("p_", "a_", "c_")):
        out.append(f"the name `{name}` carries a prefix: give the bare name, the script adds p_/a_/c_")
    if not NAME.match(name):
        out.append(f"the name `{name}` is not lower-case letters, digits and underscores (3 to 61)")
    clash = [x + name for x in ("p_", "a_", "c_") if x + name in C.labels_of(E.code_only(old_text)) | taken]
    if clash:
        out.append(f"the labels {', '.join(clash)} already exist")
    for what in ("property", "cover"):
        e = c[what]
        if re.search(r";|\bdisable\s+iff\b|@\s*\(|\bbegin\b|\bend\b|\bendproperty\b", e):
            out.append(f"the {what} is not one expression (no semicolon, clocking, disable iff, begin or end)")
        if C.ESCAPES.search(e) or re.search(r"\w\.\w", re.sub(r"\d+\.\d+", "", e)):
            out.append(f"the {what} uses an escape construct or a hierarchical name")
        if balanced("(" + e + ")", 0) != len(e) + 2:
            out.append(f"the {what}'s parentheses do not balance")
        funcs = sorted(set(re.findall(r"\$(\w+)", e)) - SYSFUNCS)
        if funcs:
            out.append(f"the {what} calls {', '.join('$' + f for f in funcs)}; allowed: "
                       f"{', '.join('$' + f for f in sorted(SYSFUNCS))}")
        # MINE.names_in leaves out SystemVerilog's own words - int in int'(x), unsigned'(x), inside
        unknown = sorted({n for n in MINE.names_in(e) if n not in allowed and n not in SV_WORDS})
        if unknown:
            out.append(f"the {what} names {', '.join(unknown)}, which the checker does not declare")
    port = reset["port"] if reset else None
    if port and SPANS.search(c["property"]) and not re.search(rf"\$past\s*\(\s*{re.escape(port)}\s*\)", c["property"]):
        out.append(f"the property spans two edges but does not read $past({port}) (lint P4)")
    key = norm(c["property"])
    same = [lab for lab, b in bodies.items() if norm(b) == key]
    if same:
        out.append(f"the property duplicates {', '.join(same)}")
    for c_msg in ("message",):
        if re.search(r"[\"%\\]", c[c_msg]):
            out.append("the message holds a quote, percent sign or backslash")
    return out


def wrap(text, first, rest, width=79):

    """Purpose: Text wrapped to the house comment width, first line and the rest indented as given."""
    return textwrap.wrap(" ".join(text.split()), width=width, initial_indent=first, subsequent_indent=rest) or [first]


def render(module, kept, cand_by_id, first_group, clock, reset, run=None, banner=True):

    """
    Purpose: The Trace-mined checkers section: the banner, then one PAC group
             per kept property, in the house form. Returns (lines, spans) -
             spans maps each candidate id to its (first, last) line in the
             section, counted from 0.
             Since: run is the run folder's name, cited beside each id (the
             ids M1, N1 restart in every run, so an id alone clashes across
             runs); banner False, for a checker that already has the
             section, adds the groups to it under a one-line note instead of
             a second banner.
    """
    rule = "/" * 80
    of_run = f" of run {run}" if run else ""
    ms = [c["id"] for c in kept if c["id"].startswith("M")]
    ns = [c["id"] for c in kept if c["id"].startswith("N")]
    what = " and ".join(x for x in (
        f"candidate{'s' if len(ms) > 1 else ''} {', '.join(ms)} (judged intended)" if ms else "",
        f"anomal{'ies' if len(ns) > 1 else 'y'} {', '.join(ns)} (the property each break shows)" if ns else "") if x)
    if banner:
        lines = ["/*", rule, "", SECTION_TITLE]
        lines += wrap(f"From {what} of the {module} trace-mining {'run ' + run if run else 'run'} (make mine), by the mine_traces task, "
                      "passed by its gate: lint clean, the module's testbench passing on the real RTL, every cover "
                      "hit. Everything above this banner is unchanged.", "         ", "         ")
        lines += ["", rule, "*/", ""]
    else:
        # the section is already there: its groups go on under a note, with no second banner
        lines = wrap(f"Trace-mined checkers, continued: {what} of the {module} trace-mining {'run ' + run if run else 'run'} (make "
                     "mine), passed by the mine_traces gate. Every line above is unchanged.", "// ", "// ") + [""]
    spans = {}
    # a module with no reset (reset_sync) gets its properties with no disable iff
    guard = f"disable iff ({'!' if reset['active'] == 0 else ''}{reset['port']})" if reset else ""
    for n, c in enumerate(kept):
        m = cand_by_id[c["id"]]
        start = len(lines)
        name = c["name"].strip()
        per = ", ".join(f"{k} {v}" for k, v in (m.get("per_trace") or {}).items())
        per = (f"tested on {per} clocks" if m["template"] not in ("implies", "next", "sticky", "bounded_response",
                                                                         "not_before", "eventually", "holds_until")
               else f"antecedent held on {per} clocks")
        lines += ["/*"]
        kind = "candidate" if c["id"].startswith("M") else "anomaly"
        lines += wrap(f"PAC(Property, Assertion, Cover) Group {first_group + n} "
                      f"(trace-mined {kind} {c['id']}{of_run}):",
                      "Purpose: ", "         ")
        lines += wrap(c["purpose"], "         ", "         ")
        lines += ["*/", ""]
        if kind == "candidate":
            lines += wrap(f"mined: {m['template']} `{m['rule']}`, support {m['support']} ({per})"
                          + (f"; restated: {m['note']}" if "restated" in (m.get("note") or "") else ""), "// ", "// ")
        else:
            at = ", ".join(f"{b['event']} ({b['trace']} clock {b['clock']})" for b in m.get("breaks") or [])
            lines += wrap(f"mined: near-rule {m['template']} `{m['rule']}`, support {m['support']}, broken at {at}; "
                          f"{c['verdict'].replace('_', ' ')}: this is the property the break shows, not the mined "
                          "rule", "// ", "// ")
        lines += ["", f"property p_{name};", "", f"  @(posedge {clock}) {guard}",
                  f"    {' '.join(c['property'].split())};", "", "endproperty", "",
                  f"a_{name}: assert property (p_{name})", "  else begin", "",
                  "    sva_pkg::note_failure($sformatf(",
                  f"     \"a_{name}: {' '.join(c['message'].split())}\"));", "", "  end", "",
                  f"c_{name}: cover property (@(posedge {clock}) {guard}",
                  f"  {' '.join(c['cover'].split())});", "", "/*", rule, "*/", ""]
        spans[c["id"]] = (start, len(lines) - 1)
    return lines, spans


def place(old, section):

    """
    Purpose: The checker with the section added directly above its last
             endmodule, every existing line kept as it was. Returns (lines,
             index of the section's first line).
    """
    at = max(n for n, l in enumerate(old) if re.match(r"\s*endmodule\b", l))
    return old[:at] + section + [""] + old[at:], at


def lint_findings(tree, sva):

    """
    Purpose: make lint on the scratch checker: (return code, [(line, text)]
             of its error findings, output). The linter finds its repository
             with git, which from inside the scratch tree would be the real
             repository - and the real checker. Git's search is stopped at
             the tree, so the linter takes the tree as its root and reads the
             scratch file.
    """
    p = subprocess.run([sys.executable, "verif_automation/tools/lint/sv_lint.py", str(sva)], cwd=tree,
                       capture_output=True, text=True,
                       env={**os.environ, "GIT_CEILING_DIRECTORIES": str(tree.parent)})
    text = p.stdout + p.stderr
    hits = [(int(m.group(1)), m.group(0)) for m in re.finditer(rf"^{re.escape(str(sva))}:(\d+): error .*$", text, re.M)]
    return p.returncode, hits, text


def run_findings(build, sva, labels):

    """
    Purpose: What a testbench run says against the new groups: the checker
             lines its build refused, and the new assertions that failed.
             Returns (lines, failed labels).
    """
    lines, failed = set(), set()
    for f in build.glob("sv/*/build.log"):
        for m in re.finditer(rf"%(?:Error|Warning)[^:]*:\s*\S*{re.escape(sva.name)}:(\d+)", f.read_text(errors="replace")):
            lines.add(int(m.group(1)))
    for f in build.glob("sv/*/run.log"):
        for m in re.finditer(r"SVA FAIL: (\w+):", f.read_text(errors="replace")):
            if m.group(1) in labels:
                failed.add(m.group(1))
    return lines, failed


def gate(module, agent, tree, sva, before_hash, before, answer, cands):

    """
    Purpose: The deterministic checks. Returns (problems, facts): problems is
             empty when the answer is accepted; facts holds the kept and
             refused properties, the new checker and what the summary needs.
             A refused property does not fail the gate - it is dropped.
    """
    facts = {"kept": [], "refused": {}, "warnings": [], "sva_diff": []}
    if C.sha_tree("rtl-systemverilog", "sva", "tb") != before_hash:                         # 1
        return ["1. the repository's RTL, checkers or testbenches changed during the run"], facts
    old_text = (REPO / sva).read_text()
    rec = json.loads((agent / "ref" / "candidates.json").read_text())
    anoms = rec.get("anomalies") or []
    problems = check_answer(answer, cands, old_text, anoms)                                   # 2
    if problems:
        return problems, facts
    cand_by_id = {c["id"]: c for c in list(cands) + list(anoms)}
    # the reset in the checker's names, or None for a module with no reset (the $past guard of step 3)
    cmap = MINE.checker_view(module)["signals"]
    reset = dict(rec["reset"], port=cmap.get(rec["reset"]["port"], rec["reset"]["port"])) if rec.get("reset") else None
    allowed = names_of(module, old_text)
    bodies = existing_bodies(old_text)
    groups, taken = [], set()
    for c in list(answer["candidates"]) + list(answer.get("anomalies") or []):               # 3
        if not str(c.get("property", "")).strip():
            continue
        why = check_property(c, allowed, old_text, bodies, taken, reset)
        if why:
            facts["refused"][c["id"]] = ["3. " + w for w in why]
            continue
        taken |= {x + c["name"].strip() for x in ("p_", "a_", "c_")}
        bodies[f"candidate {c['id']}"] = c["property"]
        groups.append(c)
    old = old_text.replace("\r\n", "\n").splitlines()
    first_group = max([int(g) for g in re.findall(r"PAC\(Property, Assertion, Cover\) Group (\d+)", old_text)] or [0]) + 1
    clock = MINE.checker_view(module)["signals"].get(rec["clock"], rec["clock"])
    reset = (dict(rec["reset"], port=MINE.checker_view(module)["signals"].get(rec["reset"]["port"], rec["reset"]["port"]))
             if rec.get("reset") else None)
    out = agent / "out" / "sva" / sva.name
    out.parent.mkdir(parents=True, exist_ok=True)
    while groups:                                                                             # 4 - 6
        section, spans = render(module, groups, cand_by_id, first_group, clock, reset, run=agent.parent.name,
                                banner=SECTION_TITLE not in old_text)
        new, at = place(old, section)
        text = "\n".join(new) + "\n"
        out.write_text(text.replace("\n", "\r\n") if b"\r\n" in (REPO / sva).read_bytes() else text)
        owner = lambda line: next((i for i, (a, b) in spans.items() if a <= line - 1 - at <= b), None)  # noqa: E731
        C.overlay(tree, agent, module, sva)
        rc, hits, ltext = lint_findings(tree, sva)
        facts["lint"] = ltext.strip()[-1500:]
        drop = {}
        for line, msg in hits:
            drop.setdefault(owner(line), []).append("4. make lint: " + msg.split(": ", 1)[-1])
        if rc and not hits:
            return ["4. make lint fails with no finding in the checker:\n" + ltext.strip()[-800:]], facts
        if None in drop:
            return ["4. make lint refuses a line outside the new groups:\n" + "\n".join(drop[None])], facts
        if not drop:
            build = tree / "build" / "baseline"
            shutil.rmtree(build, ignore_errors=True)
            status, secs, detail, _ = C.sim(module, tree, build)
            after = E.sim_result(module, build)
            labels = {"a_" + g["name"].strip(): g["id"] for g in groups}
            bad_lines, failed = run_findings(build, sva, labels)
            for line in bad_lines:
                drop.setdefault(owner(line), []).append(f"5. the testbench build refuses line {line}")
            for lab in failed:
                drop.setdefault(labels[lab], []).append(f"5. {lab} fails in the testbench on the real RTL")
            if None in drop:
                return ["5. the testbench build refuses a line outside the new groups:\n" + C.why_failed(build)], facts
            if not drop:
                pairs = {"a_" + g["name"].strip(): ["c_" + g["name"].strip()] for g in groups}
                found, warnings, hits = E.coverage(before, after, set(pairs), {"c_" + g["name"].strip()
                                                                                 for g in groups}, pairs)
                for f in found:
                    m = re.search(r"\b[ac]_(\w+)", f)
                    g = next((g["id"] for g in groups if m and g["name"].strip() == m.group(1)), None)
                    drop.setdefault(g, []).append(re.sub(r"^7\. ", "6. ", f))
                if None in drop:
                    return [re.sub(r"^7\. ", "6. ", f) for f in drop[None]], facts
                # since: an INCONCLUSIVE baseline (a zero-hit cover before any change) may stay INCONCLUSIVE; the
                # new groups' own covers were checked per label above
                ok = ("PASS",) if before.get("verdict") == "PASS" else ("PASS", "INCONCLUSIVE")
                if not drop and (status != "survived" or after["verdict"] not in ok):
                    return [f"5. the testbench does not pass on the real RTL with the new checker: verdict "
                            f"{after['verdict']} ({status}{': ' + detail if detail else ''})\n" + C.why_failed(build)], facts
                if not drop:
                    facts.update(verdict=after["verdict"], cover_hits=hits, warnings=warnings,
                                 asserts_before=before.get("asserts"), asserts_after=after["asserts"],
                                 covers_before=sum(h > 0 for h in before["covers"].values()),
                                 covers_after=sum(h > 0 for h in after["covers"].values()),
                                 covers_total_before=len(before["covers"]), covers_total_after=len(after["covers"]))
                    break
        for i, why in drop.items():
            facts["refused"][i] = why
        groups = [g for g in groups if g["id"] not in drop]
    if not groups:
        out.unlink(missing_ok=True)
        C.overlay(tree, agent, module, sva)
        shutil.copy2(REPO / sva, tree / sva)
    facts["kept"] = [g["id"] for g in groups]
    facts["kept_labels"] = {g["id"]: "a_" + g["name"].strip() for g in groups}
    if groups:
        facts["sva_diff"] = list(difflib.unified_diff(old, out.read_text().replace("\r\n", "\n").splitlines(),
                                                      f"a/{sva}", f"b/{sva}", lineterm="", n=1))
        facts["section"] = "\n".join(section)
    return [], facts


def measure_mutants(module, run_dir, tree, facts):

    """
    Purpose: Run the module's surviving mutants (those the mutation record
             shows as survived, whatever the designer decided about them)
             against the scratch tree, the new checker bound, and keep each
             result with the kept assertions among those that killed it - a
             mutant killed by existing assertions only is one the record has
             not caught up with. Returns the rows.
    """
    rec = REC.load(module)
    keys = [k for k, e in rec["mutants"].items() if REC.state(e) == "survived"]
    # the record keys mutants by what they edit, not by line: the RTL may have
    # moved since, so each is found again by its key
    ms = [m for m in R.all_mutants() if m.unit == module]
    ks = REC.keys_of(R.describe(ms))
    by_key = {ks[m.id]: m for m in ms}
    R.SIM = tree / "sim"
    R.RUN["covers"] = {}
    mined = set(facts.get("kept_labels", {}).values())
    rows = []
    print(f"{module}: running {len(keys)} surviving mutant(s) against the new checker ...", flush=True)
    for k in keys:
        decided = (REC.decision(rec["mutants"][k]) or {}).get("decision")
        if k not in by_key:
            rows.append({"id": rec["mutants"][k]["id"], "key": k, "status": "not placed", "decision": decided,
                         "detail": "no longer matches the RTL", "by_mined": []})
            continue
        status, secs, detail, extra = R.run_one(by_key[k], run_dir / "mutants", C.SIM_TIMEOUT, False)
        kb = (extra.get("killed_by") or {}).get("assertions") or []
        rows.append({"id": by_key[k].id, "key": k, "status": status, "detail": str(detail)[:160],
                     "secs": round(secs, 1), "by_mined": sorted(set(kb) & mined), "killers": sorted(kb),
                     "decision": decided})
    return rows


def latest(module, name=None):

    """Purpose: The scratch run folder of a module: the one named, else the newest."""
    runs = sorted((WORK / module).glob("*_mine_traces")) if (WORK / module).exists() else []
    if name:
        runs = [r for r in runs if r.name == name or r.name.startswith(name)]
    if not runs:
        sys.exit(f"{module}: no mine_traces run in {WORK / module}" + (f" named {name}" if name else ""))
    return runs[-1]


def counts(answer, key="candidates"):

    """Purpose: The number of candidates (or, with key anomalies, anomalies) per verdict."""
    got = (answer or {}).get(key) or []
    return {v: sum(c.get("verdict") == v for c in got) for v in (VERDICTS if key == "candidates" else ANOMALY_VERDICTS)}


def anomaly_part(answer, mrec, kept, refused):

    """
    Purpose: The summary's anomaly part: one row per anomaly with its verdict
             and what became of its property, then the bug candidates with
             the window of every event they name, the unchecked properties
             and the legal corner cases. Returns lines.
    """
    anoms = (mrec or {}).get("anomalies") or []
    if not anoms:
        return ["", "## Anomalies", "", "The miner listed no anomaly (no near-rule)."]
    by_id = {c["id"]: c for c in (answer or {}).get("anomalies") or []}
    events = {e["id"]: e for e in (mrec or {}).get("events") or []}
    order = [x["name"] for x in (mrec or {}).get("signals") or []]
    lines = ["", "## Anomalies", "",
             "Near-rules: rules that held on a large support but broke a few times. The property kept for one is "
             "the property its break shows, never the mined rule.", "",
             "| Id | Template | Rule as mined | Support | Broken at | Verdict | Existing | Property |",
             "|---|---|---|---:|---|---|---|---|"]
    for m in anoms:
        a = by_id.get(m["id"], {})
        at = ", ".join(f"{b['event']}" + (" (after reset)" if b.get("after_reset") else "")
                       + (" (after an unsampled pulse)" if b.get("after_pulse") else "") for b in m["breaks"])
        prop = ("kept: a_" + a["name"].strip() if m["id"] in kept else
                "refused by the gate" if m["id"] in refused else "-")
        lines.append(f"| {m['id']} | {m['template']} | `{m['rule']}` | {m['support']} | {at} | "
                     f"{a.get('verdict', '-')} | {', '.join(a.get('existing') or []) or '-'} | {prop} |")
    lines += ["", "Anomaly verdicts: " + ", ".join(f"{k} {v}" for k, v in counts(answer, "anomalies").items())]
    for title, verdict, what in (
            ("Bug candidates for human review (bug_candidate anomalies) - nothing is changed", "bug_candidate",
             "the break looks like a fault; read the window and the reason"),
            ("Unchecked properties the breaks show", "unchecked_property", ""),
            ("Legal corner cases", "legal_corner_case", "the mined rule is too strong; the break is legal")):
        rows = [m for m in anoms if by_id.get(m["id"], {}).get("verdict") == verdict]
        if not rows:
            continue
        lines += ["", f"### {title}", ""] + ([what, ""] if what else [])
        for m in rows:
            lines += [f"- {m['id']} `{m['rule']}` (support {m['support']}, broken {m['episodes']} time"
                      f"{'s' if m['episodes'] > 1 else ''}): {' '.join(by_id[m['id']]['reason'].split())}"]
            if verdict == "bug_candidate":
                for e in sorted({b["event"] for b in m["breaks"]}, key=lambda x: int(x[1:])):
                    ev = events.get(e)
                    if ev:
                        lines += ["", f"  {e}: trace `{ev['trace']}`, clock {ev['clock']} (VCD time {ev['time']})",
                                  "", "  ```", *("  " + x for x in MINE.window_text(ev, order).splitlines()),
                                  "  ```", ""]
    return lines


def finish(module, run_dir, rec_dir, answer, cands, facts, failures, passed, models, before, mrows, sva, mrec=None):

    """
    Purpose: Write the run's summary.md and gate.json, and the state file the
             later steps read. Returns the text to print.
    """
    by_id = {c["id"]: c for c in (answer or {}).get("candidates") or []}
    kept, refused = facts.get("kept", []), facts.get("refused", {})
    lines = [f"# Trace-mined candidates judged for `{module}` - {datetime.date.today().isoformat()} - commit "
             f"{C._commit()}", "",
             f"Scratch run: `{run_dir.name}`. Models: {', '.join(sorted(models)) or 'not reported'}. "
             f"Gate: **{'passed' if passed else 'FAILED'}**. Properties kept: {len(kept)}.", "",
             "| Id | Template | Rule | Support | Verdict | Existing | Property |", "|---|---|---|---:|---|---|---|"]
    for m in cands:
        a = by_id.get(m["id"], {})
        prop = ("kept: a_" + a["name"].strip() if m["id"] in kept else
                "refused by the gate" if m["id"] in refused else
                "needs a dut_ port: " + ", ".join(m.get("missing_in_checker") or []) if a.get("verdict") == "intended"
                and not m.get("expressible") else "-")
        lines.append(f"| {m['id']} | {m['template']} | `{m['rule']}` | {m['support']} | {a.get('verdict', '-')} | "
                     f"{', '.join(a.get('existing') or []) or '-'} | {prop} |")
    lines += ["", "Verdicts: " + ", ".join(f"{k} {v}" for k, v in counts(answer).items())]
    restated = [m["id"] for m in cands if by_id.get(m["id"], {}).get("verdict") == "intended"
                and not m.get("expressible") and str(by_id[m["id"]].get("property", "")).strip()]
    if restated:
        lines += ["", "Restated by the judge over the checker's own ports and $past (not expressible as drafted): "
                  + ", ".join(restated) + "."]
    for title, verdict, what in (("Intended", "intended", ""),
                                 ("Test-weakness notes (coincidence) - nothing is changed", "coincidence",
                                  "the stimulus never broke it, but the module does not promise it"),
                                 ("Bug candidates for human review (looks_wrong) - nothing is changed", "looks_wrong",
                                  "the traces hold a rule the contract or comments contradict"),
                                 ("Already checked", "already_checked", "")):
        rows = [m for m in cands if by_id.get(m["id"], {}).get("verdict") == verdict]
        if rows:
            lines += ["", f"## {title}", ""] + ([what, ""] if what else [])
            lines += [f"- {m['id']} `{m['rule']}` (support {m['support']}): {' '.join(by_id[m['id']]['reason'].split())}"
                      for m in rows]
    lines += anomaly_part(answer, mrec, kept, refused)
    if refused:
        lines += ["", "## Refused by the gate - not added", ""]
        for i, why in refused.items():
            lines += [f"- {i}: " + "; ".join(" ".join(w.split()) for w in why)]
    if facts.get("cover_hits"):
        lines += ["", "## New covers on the real RTL", "", "| Cover | Hits |", "|---|---:|"] + [
            f"| {c} | {h} |" for c, h in facts["cover_hits"].items()]
    if facts.get("asserts_after") is not None:
        lines += ["", f"Assertions armed: {facts.get('asserts_before')} before, {facts['asserts_after']} after. "
                      f"Covers hit: {facts.get('covers_before')} of {facts.get('covers_total_before')} before, "
                      f"{facts.get('covers_after')} of {facts.get('covers_total_after')} after. "
                      f"Testbench verdict: {facts.get('verdict')} (was {before.get('verdict')})."]
    for w in facts.get("warnings") or []:
        lines += ["", f"Warning: {w}"]
    if mrows is not None:
        lines += ["", "## Surviving mutants against the new checker", "",
                  f"Killed by a kept property: {sum(bool(r['by_mined']) for r in mrows)} of {len(mrows)}; by a kept "
                  f"property alone: {sum(bool(r['by_mined']) and set(r.get('killers', [])) <= set(r['by_mined']) for r in mrows)}. "
                  "A mutant killed only by existing assertions was already caught by the checker before this "
                  "run; its record has not been updated since.", "",
                  "| Mutant | Key | Decision | Result | Kept properties that fail | Every assertion that fails |",
                  "|---|---|---|---|---|---|"]
        lines += [f"| {r['id']} | {r.get('key', '-')} | {r.get('decision') or '-'} | {r['status']} | "
                  f"{', '.join(r['by_mined']) or '-'} | {', '.join(r.get('killers') or []) or r['detail'] or '-'} |"
                  for r in mrows]
    if facts.get("sva_diff"):
        lines += ["", "## Checker additions", "", "```diff", *facts["sva_diff"], "```"]
    if answer and answer.get("note"):
        lines += ["", f"Agent's note: {answer['note']}"]
    if failures:
        lines += ["", "## Gate failures", ""] + [f"- {x}" for x in failures]
    if facts.get("spend"):
        lines += ["", "Agent use (API-equivalent cost, a subscription is not billed per token): " + "; ".join(
            f"attempt {x['attempt']}: {x['turns']} turns, {x['tokens_in']} in / {x['tokens_out']} out, "
            f"${x['cost_usd']}" if x.get("turns") is not None else f"attempt {x['attempt']}: not reported"
            for x in facts["spend"])]
    (rec_dir / "summary.md").write_text("\n".join(lines) + "\n")
    (rec_dir / "gate.json").write_text(json.dumps({"problems": failures, "kept": kept, "refused": refused,
                                                   "mutants": mrows, "facts": {k: v for k, v in facts.items()
                                                                               if k not in ("sva_diff", "section")}},
                                                  indent=1) + "\n")
    if facts.get("section"):
        (rec_dir / "mined_section.sv").write_text(facts["section"] + "\n")
    (run_dir / "state.json").write_text(json.dumps(
        {"module": module, "gate_passed": passed, "sva_sha": E.sha_file(sva), "kept": kept,
         "refused": sorted(refused), "mutants": mrows}, indent=1) + "\n")
    head = lines[:4] + ["Verdicts: " + ", ".join(f"{k} {v}" for k, v in counts(answer).items()),
                        "Anomaly verdicts: " + ", ".join(f"{k} {v}" for k, v in counts(answer, "anomalies").items())]
    nxt = (f"next: make mine_traces_show MODULE={module}, then make mine_traces_promote MODULE={module}"
           if passed and kept else "nothing to promote" if passed else
           f"the gate failed: the problems are in {rec_dir / 'summary.md'} (Gate failures)")
    return "\n".join(head) + f"\nrun record: {rec_dir}\n{nxt}"


def do_run(args):

    """
    Purpose: Ask the agent to judge the module's candidates, gate the
             properties, keep the run record and the evidence.
    """
    keep = not args.no_record and not args.dry_run
    for module in args.modules.split(","):
        # since: a module whose own target binds no checker is gated on the cocotb suite it was mined from
        gate_target(module)
        if R.target_of(module)[0] in C.NO_SVA_TARGETS:
            sys.exit(f"{module}: its testbench ({R.target_of(module)[0]}) binds no checkers, so a new check is "
                     "never run - set CLOSE_TARGET=tb_top_cocotb in the environment for pmic_top's cocotb suite")
        contract, crec = E.contract_of(module)
        mined, mrec = candidates_of(module, crec["file"])
        cands = mrec["candidates"]
        anoms = mrec.get("anomalies") or []
        if not cands and not anoms:
            print(f"{module}: make mine found no candidates and no anomalies - nothing to judge")
            continue
        stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
        run_dir = WORK / module / f"{stamp}_mine_traces"
        agent, tree, sva, rtl = prepare(module, run_dir, contract, crec, mined)
        rec_dir = run_dir / "record"
        (rec_dir / "attempts").mkdir(parents=True)
        write_settings(agent / "settings.json", agent)
        shutil.copy2(agent / "settings.json", rec_dir / "settings.json")
        for name in ("candidates.json", "candidates.md", "quality.md"):
            if (mined / name).exists():
                shutil.copy2(mined / name, rec_dir / name)
        cmd = agent_command(args.model, args.effort, agent / "settings.json")
        (rec_dir / "command.txt").write_text(" ".join(c if " " not in c and "{" not in c else repr(c) for c in cmd)
                                             + f"   < attempts/NN_prompt.txt   (run in {agent})\n")
        if args.dry_run:
            (rec_dir / "attempts" / "01_prompt.txt").write_text(prompt_for(module, agent, sva, rtl, []))
            print(f"{module}: dry run - prompt and command in {rec_dir}")
            continue
        before_hash = C.sha_tree("rtl-systemverilog", "sva", "tb")
        # since: a suite that outlasts SIM_TIMEOUT gets its own allowance, for both of the gate's runs
        C.SIM_TIMEOUT = max(C.SIM_TIMEOUT, SUITE_TIMEOUT.get(module, 0))
        before = E.before_run(module, run_dir, tree)
        # since: a suite whose baseline already has a zero-hit cover - of another block's checker the build
        # binds, as tb_host_if's input_debounce covers - reads INCONCLUSIVE before the agent; it is measured
        # against as it is, and the per-label cover checks decide (as expand_checkers does)
        if before["status"] != "survived" or before.get("verdict") not in ("PASS", "INCONCLUSIVE"):
            sys.exit(f"{module}: the testbench does not pass with the unchanged checker ({before['status']}, "
                     f"verdict {before.get('verdict')}) - nothing can be measured against it")
        failures, facts, answer, models, spend = [], {}, None, set(), []
        for attempt in range(1, MAX_ATTEMPTS + 1):
            prompt = prompt_for(module, agent, sva, rtl, failures)
            (rec_dir / "attempts" / f"{attempt:02d}_prompt.txt").write_text(prompt)
            print(f"{module}: asking for a verdict on {len(cands)} candidates and {len(anoms)} "
                  f"anomal{'y' if len(anoms) == 1 else 'ies'} (attempt {attempt}) ...", flush=True)
            try:
                p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=agent, timeout=3600)
            except FileNotFoundError:
                sys.exit(f"'{T.CLAUDE}' not found - install the agent and log in, or point the agent command variable at it (see ai/README.md)")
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
            (rec_dir / "answer.json").write_text(json.dumps(answer, indent=1) + "\n")
            failures, facts = gate(module, agent, tree, sva, before_hash, before, answer, cands)
            (rec_dir / "attempts" / f"{attempt:02d}_gate.json").write_text(
                json.dumps({"problems": failures, "kept": facts.get("kept"), "refused": facts.get("refused")},
                           indent=1) + "\n")
            print("    gate: " + ("passed" if not failures else f"{len(failures)} problem(s)") +
                  f", {len(facts.get('kept') or [])} kept, {len(facts.get('refused') or {})} refused", flush=True)
            for x in failures:
                print("      - " + "\n        ".join(x.splitlines()[:6]), flush=True)
            if not failures:
                break
        facts["spend"] = spend
        passed = answer is not None and not failures
        mrows = measure_mutants(module, run_dir, tree, facts) if passed and args.mutants and facts.get("kept") else None
        summary = finish(module, run_dir, rec_dir, answer, cands, facts, failures, passed, models, before, mrows, sva,
                         mrec)
        if keep:
            n = counts(answer)
            na = counts(answer, "anomalies")
            header = {"date": datetime.date.today().isoformat(), "commit": C._commit(), "task": "mine_traces",
                      "agent": "the agent, non-interactive, read tools only, in a scratch folder",
                      "models": sorted(models)}
            killed = (f"; of {len(mrows)} surviving mutants rerun, {sum(bool(r['by_mined']) for r in mrows)} fail a "
                      f"kept property, {sum(bool(r['by_mined']) and set(r['killers']) <= set(r['by_mined']) for r in mrows)} "
                      "fail only kept ones" if mrows is not None else "")
            kept = len(facts.get("kept") or [])
            dest = T.save_evidence(rec_dir, header,
                                   f"the {len(cands)} trace-mining candidates and {len(anoms)} "
                                   f"anomal{'y' if len(anoms) == 1 else 'ies'} of `{module}` "
                                   f"(mined at {mrec.get('commit')}), its trace-quality report, contract (extracted at "
                                   f"{crec['extracted']['commit']}), checker, testbench and RTL, read-only",
                                   f"{len(cands)} candidate verdicts: {n['intended']} intended, {n['already_checked']} "
                                   f"already checked, {n['coincidence']} coincidence, {n['looks_wrong']} looks wrong; "
                                   f"{len(anoms)} anomaly verdict{'' if len(anoms) == 1 else 's'}: "
                                   f"{na['legal_corner_case']} legal corner case, "
                                   f"{na['unchecked_property']} unchecked property, {na['bug_candidate']} bug "
                                   f"candidate (for human review); "
                                   f"{kept} propert{'y' if kept == 1 else 'ies'} passed the gate{killed}; files in "
                                   f"scratch run {run_dir.name}",
                                   "deterministic: repository unchanged, every candidate judged once, cited labels "
                                   "exist, each property one expression in the checker's names with no escape and "
                                   "no duplicate, in its own section below every existing line, lint clean, "
                                   "testbench verdict PASS on the real RTL, every new cover hit, no cover lost, "
                                   "assertions armed up by the number kept")
            if (agent / "out").is_dir():
                shutil.copytree(agent / "out", dest / "out", dirs_exist_ok=True)
            shutil.copy2(contract, dest / "contract.json")
            st = json.loads((run_dir / "state.json").read_text())
            st["evidence"] = str(dest)
            (run_dir / "state.json").write_text(json.dumps(st, indent=1) + "\n")
        print(summary)


def do_recheck(args):

    """
    Purpose: Run the gate again on a scratch run's kept answer, with no AI
             call - after the designer has edited answer.json by hand, or
             after the gate itself changed. The run's state and summary are
             updated; nothing is added to the evidence.
    """
    module = args.modules
    # since: the same testbench as the run (gate_target())
    gate_target(module)
    run_dir = latest(module, args.run)
    rec_dir = run_dir / "record"
    if not (rec_dir / "answer.json").exists():
        sys.exit(f"{run_dir.name} has no answer to check")
    answer = json.loads((rec_dir / "answer.json").read_text())
    mrec = json.loads((rec_dir / "candidates.json").read_text())
    cands = mrec["candidates"]
    agent, tree, sva, _ = C.prepare_tree(module, run_dir)
    C.SIM_TIMEOUT = max(C.SIM_TIMEOUT, SUITE_TIMEOUT.get(module, 0))  # since: as do_run
    before = E.before_run(module, run_dir, tree)
    problems, facts = gate(module, agent, tree, sva, C.sha_tree("rtl-systemverilog", "sva", "tb"), before, answer,
                           cands)
    mrows = measure_mutants(module, run_dir, tree, facts) if not problems and args.mutants and facts.get("kept") else None
    print(finish(module, run_dir, rec_dir, answer, cands, facts, problems, not problems, set(), before, mrows, sva,
                 mrec))


def do_show(args):

    """Purpose: Print the run's summary and the new section, for the designer to read."""
    run_dir = latest(args.modules, args.run)
    for f in ("summary.md", "mined_section.sv"):
        if (run_dir / "record" / f).exists():
            print(f"----- {f} -----")
            print((run_dir / "record" / f).read_text())


def do_promote(args):

    """
    Purpose: The designer's step: copy the checker with the kept properties
             from the scratch run into sva/. Refuses unless the gate passed, a
             property was kept, and the checker in sva/ is still the one the
             run started from. Commits nothing.
    """
    module = args.modules
    run_dir = latest(module, args.run)
    state = json.loads((run_dir / "state.json").read_text())
    if not state["gate_passed"]:
        sys.exit("promote needs a run that passed the gate")
    sva, _ = C.module_files(module)
    new = run_dir / "agent" / "out" / "sva" / sva.name
    if not state.get("kept") or not new.exists():
        sys.exit(f"{run_dir.name} kept no property: nothing to promote")
    if state.get("sva_sha") != E.sha_file(sva):
        sys.exit(f"{sva} has changed since the run was gated: run make mine_traces_recheck MODULE={module} first")
    old = (REPO / sva).read_text().replace("\r\n", "\n").splitlines()
    ops = difflib.SequenceMatcher(None, old, new.read_text().replace("\r\n", "\n").splitlines(),
                                  autojunk=False).get_opcodes()
    if any(t in ("delete", "replace") for t, *_ in ops):
        sys.exit(f"{run_dir.name} changes existing lines of {sva}: refused, the section only adds")
    shutil.copy2(new, REPO / sva)
    print(f"promoted: {sva} ({len(state['kept'])} trace-mined properties: {', '.join(state['kept'])})")
    print(f"now run the module's testbench on the real tree (make -C sim tb_{module}) and review with git diff; "
          "nothing is committed")


def main():

    """Purpose: The steps of the flow."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    for name in ("run", "recheck", "show", "promote"):
        s = sub.add_parser(name)
        s.add_argument("--modules", required=True, help="the module")
        s.add_argument("--run", help="a scratch run's name (default: the newest)")
        if name in ("run", "recheck"):
            s.add_argument("--mutants", action="store_true", help="run the surviving mutants against the result")
        if name == "run":
            s.add_argument("--model")
            s.add_argument("--effort", choices=T.EFFORTS)
            s.add_argument("--dry-run", action="store_true")
            s.add_argument("--no-record", action="store_true")
    args = ap.parse_args()
    {"run": do_run, "recheck": do_recheck, "show": do_show, "promote": do_promote}[args.step](args)


if __name__ == "__main__":
    main()
