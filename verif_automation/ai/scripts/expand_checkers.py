#!/usr/bin/env python3
#
# Filename:         expand_checkers.py
#
# File Description: The AI step that compares a module's checker against its
#                   extracted contract (make contract) and adds the checks
#                   that are missing. The agent reads the contract clause by
#                   clause, names the existing assertions that check each one,
#                   and writes the missing ones into a copy of the checker, in
#                   a scratch folder, under the rules in
#                   tasks/expand_checkers/RULES.md. Nothing in the repository
#                   changes until the designer promotes the result.
#
#                   The flow, one command per step (each is a make target):
#                     run      make expand          the agent adds checks in
#                                                   scratch; a gate checks them
#                     recheck  make expand_recheck  the gate again, no AI, after
#                                                   a hand edit of the scratch files
#                     load     make expand_load     a kept run back into scratch,
#                                                   gated at once, no AI
#                     show     make expand_show     the summary, the clause table,
#                                                   the new checker
#                     promote  make expand_promote  the designer copies the result
#                                                   into sva/
#
#                   It is built on close_gaps.py and uses its pieces: the
#                   scratch tree, the permission settings, the agent command
#                   (named by the same environment variable as for every AI
#                   step, see triage_mutants.py), the escape and additions-only checks, lint and the
#                   testbench run.
#
#                   What the agent sees: the module's contract, its checker
#                   and testbench, and the shared checker helpers. Not the
#                   RTL, not other modules. What it may write: only
#                   out/sva/<checker> and out/pkg_request.md.
#
#                   The gate (deterministic, run after the agent answers):
#                     1. only allowed paths were written
#                     2. the real RTL, checkers and testbenches are unchanged
#                     3. no escape constructs; every assertion / cover /
#                        property the checker had is still there; the
#                        Contract-extracted checkers section banner is
#                        present once, in the house banner form, below every
#                        existing group (handwritten and gap closure) and
#                        above endmodule, with every new assertion, cover and
#                        property below it; every changed existing line is
#                        counted for the designer's approval. "Present
#                        once" counts the banners the run adds: a checker
#                        that already has a Contract-extracted checkers
#                        section from an earlier run keeps that banner as an
#                        existing line, and the run adds exactly one new
#                        banner, below every existing line - so a module can
#                        take a second contract run
#                     4. the answer matches the file: every added label is new
#                        in it, every new label is claimed by a clause, every
#                        new assertion has a paired cover, every label cited as
#                        already checking a clause exists
#                     5. the new checker passes make lint
#                     6. the module's testbench passes on the real RTL with
#                        the new checker bound - verdict PASS from result.tsv,
#                        not only "no assertion failed"
#                     7. per label, from covers.tsv and asserts.tsv against a
#                        run of the unchanged checker taken before the agent
#                        was asked: every new cover is hit, every new
#                        assertion's paired cover is hit, no cover hit before
#                        drops to zero, and the assertions armed rise by
#                        exactly the number added
#                   A failed gate gives the agent another attempt, shown the
#                   failures (MAX_ATTEMPTS in all).
#
#                   Usage: expand_checkers.py run     --modules m [--model N] [--effort E]
#                                                     [--dry-run] [--no-record]
#                          expand_checkers.py load    --modules m --from <evidence/ai_runs folder>
#                          expand_checkers.py recheck --modules m [--run NAME]
#                          expand_checkers.py show    --modules m [--run NAME]
#                          expand_checkers.py promote --modules m [--run NAME] [--approve-edits]
#
# Global variables: REPO, TASK, WORK, CONTRACT, MAX_ATTEMPTS, THIN, BANNER,
#                   RULE_LINE, SECTION_BANNER, ASSERT_LABEL, COVER_LABEL,
#                   STATUSES - see below

import argparse
import datetime
import difflib
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import close_gaps as C  # noqa: E402

R, T = C.R, C.T

# REPO: the repository root
REPO = C.REPO
# TASK: the task folder - rules, instructions and output schema
TASK = HERE.parent / "tasks" / "expand_checkers"
# WORK: where the scratch workspaces go, in build/ which git ignores:
#       WORK/<module>/<run>/{agent,tree,record}
WORK = REPO / "verif_automation" / "build" / "checker_expansion"
# CONTRACT: where make contract writes the contracts
CONTRACT = REPO / "verif_automation" / "build" / "contract"
# MAX_ATTEMPTS: requests per run - the first, and up to two more, each shown what the gate refused
MAX_ATTEMPTS = 3
# THIN: a new cover hit fewer times than this is reported as thin (as run_tb.sh does)
THIN = 10
# BANNER: the title line of the section banner that opens the added section -
#         a block comment framed by //////// rule lines, written out in
#         SECTION_BANNER below
BANNER = re.compile(r"^\s*Section:\s*contract[\s_-]*extracted\s+checkers\b", re.I)
# RULE_LINE: a //////// rule line, as the PAC groups are separated by (lint N3)
RULE_LINE = re.compile(r"^\s*/{16,}\s*$")
# SECTION_BANNER: the banner the agent is told to copy, for the gate's messages
SECTION_BANNER = ("/*\n" + "/" * 80 + "\n\nSection: CONTRACT-EXTRACTED CHECKERS\n"
                  "         Clauses <ids> of the {module} contract ...\n\n" + "/" * 80 + "\n*/")
# ASSERT_LABEL / COVER_LABEL: a labelled assertion / cover in code (comments blanked first)
ASSERT_LABEL = re.compile(r"\b(\w+)\s*:\s*assert\b")
COVER_LABEL = re.compile(r"\b(\w+)\s*:\s*cover\b")
# STATUSES: the statuses that add no checks
STATUSES = ("already_checked", "scoreboard", "needs_stimulus", "needs_dut_port", "cross_module", "static",
            "untestable")


def code_only(text):

    """Purpose: The text with its comments and strings blanked, line count kept."""
    return C.STRIP.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def labels(text, rx):

    """Purpose: The labels of one kind (ASSERT_LABEL or COVER_LABEL) in a checker's code."""
    return set(rx.findall(code_only(text)))


def contract_of(module):

    """
    Purpose: The module's contract from make contract, refused unless it was
             extracted at HEAD from an RTL file with no uncommitted change -
             a contract older than the RTL would have the agent check what
             the module used to promise. Returns (json path, record).
    """
    f = CONTRACT / f"{module}.json"
    if not f.exists():
        sys.exit(f"{module}: no contract in {f.relative_to(REPO)} - run make contract first")
    rec = json.loads(f.read_text())
    head = C._commit()
    got = str((rec.get("extracted") or {}).get("commit", ""))
    if not got or not (head.startswith(got) or got.startswith(head)):
        sys.exit(f"{module}: the contract was extracted at {got or 'an unknown commit'}, HEAD is {head} - "
                 "run make contract again")
    dirty = subprocess.run(["git", "status", "--porcelain", "--", rec["file"]], cwd=REPO, capture_output=True,
                           text=True).stdout.strip()
    if dirty:
        sys.exit(f"{module}: {rec['file']} has uncommitted changes, so the contract at HEAD may not be its "
                 "contract - commit or revert them, then run make contract")
    return f, rec


def prepare(module, run_dir, contract):

    """
    Purpose: Build the run's folders: agent/ (what the agent sees: the
             contract, the checker, the testbench, the shared helpers, and
             out/ seeded with a copy of the checker) and tree/ (a scratch
             copy of the repository parts a testbench run needs).
    """
    sva, tb = C.module_files(module)
    agent = run_dir / "agent"
    for d in ("ref/sva", "ref/tb", "ref/contract", "out/sva"):
        (agent / d).mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / sva, agent / "ref" / "sva" / sva.name)
    seed_out(agent, sva)
    for f in C.FILES_SHARED:
        shutil.copy2(REPO / f, agent / "ref" / "sva" / pathlib.Path(f).name)
    if (REPO / tb).is_dir():
        shutil.copytree(REPO / tb, agent / "ref" / "tb" / tb.name, dirs_exist_ok=True)
    else:
        shutil.copy2(REPO / tb, agent / "ref" / "tb" / tb.name)
    shutil.copy2(REPO / "verif_automation" / "tools" / "lint" / "RULES.md", agent / "ref" / "lint_RULES.md")
    for name in (contract.name, contract.with_suffix(".md").name, "pmic_types_pkg.md"):
        if (contract.parent / name).exists():
            shutil.copy2(contract.parent / name, agent / "ref" / "contract" / name)
    return agent, C.prepare_tree(module, run_dir)[1], sva, tb


def seed_out(agent, sva):

    """
    Purpose: Put a copy of the checker into out/, where it is missing, so the
             agent adds to it with Edit instead of retyping it. A copy left
             unchanged is dropped by the gate, so this runs before every attempt.
    """
    if not (agent / "out" / "sva" / sva.name).exists():
        shutil.copy2(REPO / sva, agent / "out" / "sva" / sva.name)


def agent_command(model, effort, settings, task=None):

    """
    Purpose: The agent command for one request: the same as the other AI
             steps (triage_mutants.command, whose environment variable
             names the command), with the task's schema (this task's, or
             the task folder given - shadow_model.py uses it too), the
             tools to write into out/ and this run's own settings file.
    """
    cmd = T.command(model, task or TASK, effort)
    cmd[cmd.index("--tools") + 1] = "Read,Grep,Glob,Write,Edit"
    cmd[cmd.index("--settings") + 1] = str(settings)
    return cmd


def prompt_for(module, agent, sva, tb, failures):

    """
    Purpose: The prompt: the rules, the task with the contract filled in,
             and - on a later attempt - what the gate refused.
    """
    md = agent / "ref" / "contract" / f"{module}.md"
    contract = md.read_text() if md.exists() else (agent / "ref" / "contract" / f"{module}.json").read_text()
    where = (f"its testbench is the cocotb suite in `ref/tb/{tb.name}/`." if (REPO / tb).is_dir() else
             f"its testbench is `ref/tb/{tb.name}`.")
    text = ((TASK / "RULES.md").read_text() + "\n---\n\n"
            + (TASK / "TASK.md").read_text().replace("{contract}", contract).replace("{checker}", sva.name)
            .replace("{testbench}", where).replace("<module>", module))
    if failures:
        text += ("\n## The previous attempt was refused\n\nThe files you wrote are still in `out/`. Fix them; "
                 "do not start again unless needed. The gate refused:\n\n" + "\n".join(f"- {f}" for f in failures) + "\n")
    return text


def sim_result(module, build):

    """
    Purpose: What one testbench run left in its build folder: the verdict
             (result.tsv), the hits of every cover of the module's checker
             (covers.tsv) and the assertions armed in it (asserts.tsv).
    """
    sva, _ = C.module_files(module)
    target, top = R.target_of(module)
    d = build / R.FLOWS.get(target, "sv") / top
    res = (d / "result.tsv").read_text().split("\t") if (d / "result.tsv").exists() else []
    covers, asserts = {}, None
    if (d / "covers.tsv").exists():
        for row in (d / "covers.tsv").read_text().splitlines():
            f = row.split("\t")
            if len(f) >= 3 and f[0] == sva.name and f[1].isdigit():
                covers[f[2]] = covers.get(f[2], 0) + int(f[1])
    if (d / "asserts.tsv").exists():
        for row in (d / "asserts.tsv").read_text().splitlines():
            f = row.split("\t")
            if len(f) >= 2 and f[0] == sva.name and f[1].strip().isdigit():
                asserts = int(f[1])
    return {"verdict": res[2] if len(res) > 2 else "none", "covers": covers, "asserts": asserts}


def before_run(module, run_dir, tree):

    """
    Purpose: The run of the unchanged checker that the per-label checks are
             compared against, taken on the scratch tree before the agent's
             file is put in it, and kept in run_dir/before.json.
    """
    f = run_dir / "before.json"
    if f.exists():
        return json.loads(f.read_text())
    print(f"{module}: running the testbench with the unchanged checker, for the coverage it starts from ...",
          flush=True)
    status, secs, detail, _ = C.sim(module, tree, tree / "build" / "before")
    out = {"status": status, "detail": detail, "secs": round(secs), **sim_result(module, tree / "build" / "before")}
    f.write_text(json.dumps(out, indent=1) + "\n")
    return out


def check_answer(answer, old_text, new_asserts, new_covers):

    """
    Purpose: Gate step 4: the structured answer against the file. Returns
             (problems, pairs) - pairs maps each new assertion to the covers
             it is paired with (c_<name> for a_<name>, and the covers its
             clause added).
    """
    problems, pairs = [], {}
    clauses = (answer or {}).get("clauses") or []
    if not clauses:
        return ["4. the answer lists no clauses: list every clause of the contract with its status"], pairs
    ids = [c.get("id") for c in clauses]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        problems.append(f"4. clause ids listed twice: {', '.join(map(str, dup))}")
    old_labels = C.labels_of(old_text)
    claimed_a, claimed_c = set(), set()
    for c in clauses:
        cid, st = c.get("id"), c.get("status")
        a, cv = set(c.get("added_asserts") or []), set(c.get("added_covers") or [])
        if st == "added" and not a:
            problems.append(f"4. clause {cid} is `added` but names no added assertion")
        if st != "added" and (a or cv):
            problems.append(f"4. clause {cid} is `{st}` but names added labels {', '.join(sorted(a | cv))}: "
                            "only an `added` clause adds labels")
        if st == "already_checked" and not c.get("existing"):
            problems.append(f"4. clause {cid} is `already_checked` but names no existing assertion that checks it")
        unknown = [x for x in c.get("existing") or [] if x not in old_labels]
        if unknown:
            problems.append(f"4. clause {cid} cites labels the checker did not have: {', '.join(unknown)}")
        for x in a:
            pairs.setdefault(x, set()).update(cv)
        claimed_a |= a
        claimed_c |= cv
    for x, what in ((claimed_a - new_asserts, "assertions"), (claimed_c - new_covers, "covers")):
        if x:
            problems.append(f"4. the answer names {what} that are not new in the file: {', '.join(sorted(x))}")
    for x, what in ((new_asserts - claimed_a, "assertions"), (new_covers - claimed_c, "covers")):
        if x:
            problems.append(f"4. new {what} in the file that no clause names: {', '.join(sorted(x))}")
    for a in new_asserts:
        twin = "c_" + a[2:] if a.startswith("a_") else None
        p = pairs.setdefault(a, set())
        if twin in new_covers:
            p.add(twin)
        if not p:
            problems.append(f"4. new assertion {a} has no paired cover: add `c_{a[2:] if a.startswith('a_') else a}` "
                            "on its antecedent, or name the cover in its clause's added_covers")
    return problems, {a: sorted(p) for a, p in pairs.items()}


def coverage(before, after, new_asserts, new_covers, pairs):

    """
    Purpose: Gate step 7, per label: each new cover hit; each new
             assertion's paired cover hit; no cover hit before now at zero;
             the assertions armed up by exactly the number added. Returns
             (problems, warnings, the hits of the new covers).
    """
    problems, warnings = [], []
    hits = {c: after["covers"].get(c) for c in sorted(new_covers)}
    for c, h in hits.items():
        if h is None:
            problems.append(f"7. new cover {c} is not in covers.tsv: it was not built or not seen by the run")
        elif h == 0:
            problems.append(f"7. new cover {c} was never hit (0 hits) on the real RTL: its antecedent is not reached "
                            "by the testbench. A clause the testbench never drives is `needs_stimulus`, not added")
        elif h < THIN:
            warnings.append(f"new cover {c} is thin: {h} hits (under {THIN})")
    for a in sorted(new_asserts):
        if not any((hits.get(c) or 0) > 0 for c in pairs.get(a, [])):
            problems.append(f"7. new assertion {a} has no paired cover with hits > 0 ({', '.join(pairs.get(a, [])) or 'none'})")
    lost = sorted(c for c, h in before["covers"].items() if h > 0 and not after["covers"].get(c))
    if lost:
        problems.append(f"7. covers hit before are now at zero or gone: {', '.join(lost)}")
    if before.get("asserts") is None or after.get("asserts") is None:
        problems.append("7. asserts.tsv gives no count for the checker, before or after")
    elif after["asserts"] - before["asserts"] != len(new_asserts):
        problems.append(f"7. assertions armed went from {before['asserts']} to {after['asserts']}, but "
                        f"{len(new_asserts)} were added: every new assertion must be armed, and no other change")
    return problems, warnings, hits


def section_problems(module, allowed, old, new, ops, added_at):

    """
    Purpose: The section banner check (gate step 3). The added groups sit in
             one section of their own, opened by the Contract-extracted
             checkers banner: a block comment framed by //////// rule lines,
             added once, below every line the checker already had (its
             handwritten groups and any gap-closure groups) and above
             endmodule. Every new assertion, cover and property sits below
             it. Returns one problem per failed check.
             Only the banner this run adds is judged: a checker that
             already has a Contract-extracted checkers section from an
             earlier run (a module's second contract run) keeps it as an
             existing line, and the run adds exactly one new banner below
             every existing line, that earlier section included.
    """
    where = f"3. out/{allowed}"
    form = SECTION_BANNER.format(module=module)
    hits = [n for n, l in enumerate(new) if BANNER.search(l)]
    # the banners this run added; an earlier run's banner is an existing
    # line, kept (a kept line is an `equal` line of the diff, not in added_at)
    hits = [n for n in hits if n in added_at]
    earlier = sum(bool(BANNER.search(l)) for l in old)
    if not hits:
        return [f"{where}: no Contract-extracted checkers section banner" + (" added" if earlier else "") + ". "
                + (f"The checker already has {earlier} from an earlier run; that one stays as it is, and this "
                   "run opens its own section with a new banner. " if earlier else "")
                + f"Open the added section, below the last existing group and above endmodule, with this block "
                f"comment:\n{form}"]
    if len(hits) > 1:
        return [f"{where}: the Contract-extracted checkers banner is added {len(hits)} times (lines "
                f"{', '.join(str(n + 1) for n in hits)}); write it once, above every group you add"]
    b = hits[0]
    problems = []
    above = [n for n in range(b - 1, -1, -1) if new[n].strip()]
    below = [n for n in range(b + 1, len(new)) if new[n].strip()]
    rule_below = next((n for n in below if RULE_LINE.match(new[n]) or "*/" in new[n]), None)
    framed = (len(above) >= 2 and RULE_LINE.match(new[above[0]]) and new[above[1]].strip() == "/*"
              and rule_below is not None and RULE_LINE.match(new[rule_below])
              and next((new[n].strip() for n in below if n > rule_below), "") == "*/")
    if not framed:
        problems.append(f"{where} line {b + 1}: the section banner is not in the house form - a block comment "
                        f"whose title line sits between two //////// rule lines:\n{form}")
    kept = {j for t, i1, i2, j1, j2 in ops if t == "equal" for j in range(j1, j2)}
    late = [n for n in sorted(kept) if n > b and new[n].strip()
            and not re.match(r"\s*(endmodule\b|`default_nettype\b)", new[n])]
    if late:
        problems.append(f"{where} line {b + 1}: the section banner sits above existing lines (first: line "
                        f"{late[0] + 1}, `{new[late[0]].strip()[:80]}`). It goes below the checker's last "
                        "existing group - handwritten and gap closure alike - directly above endmodule")
    if not any(re.match(r"\s*endmodule\b", new[n]) for n in range(b + 1, len(new))):
        problems.append(f"{where} line {b + 1}: no endmodule below the section banner")
    code = code_only("\n".join(new)).splitlines()
    early = sorted({m.group(1) or m.group(2) for n, l in enumerate(code[:b]) if n in added_at
                    for m in C.LABEL.finditer(l)} - C.labels_of("\n".join(old)))
    if early:
        problems.append(f"{where}: {', '.join(early)} added above the Contract-extracted checkers banner; every new "
                        "assertion, cover and property goes in the section below it")
    return problems


def gate(module, agent, tree, sva, before_hash, before, answer):

    """
    Purpose: The deterministic checks on what the agent wrote. Returns
             (problems, facts): problems is empty when every check passes;
             facts holds what the summary and the later steps need.
    """
    problems, facts = [], {"sva_diff": [], "sva_changed": 0, "pkg_request": "", "warnings": []}
    out = agent / "out"
    allowed = f"sva/{sva.name}"
    f = out / allowed
    old_text = (REPO / sva).read_text()
    # a seeded copy the agent did not change is no answer: drop it
    if f.exists() and f.read_bytes().replace(b"\r\n", b"\n") == (REPO / sva).read_bytes().replace(b"\r\n", b"\n"):
        f.unlink()
    written = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    for w in written:                                                   # 1
        if w not in (allowed, "pkg_request.md"):
            problems.append(f"1. wrote a path that is not allowed: out/{w}")
    if C.sha_tree("rtl-systemverilog", "sva", "tb") != before_hash:       # 2
        problems.append("2. the repository's RTL, checkers or testbenches changed during the run")
    if (out / "pkg_request.md").exists():
        facts["pkg_request"] = (out / "pkg_request.md").read_text()
    if problems:
        return problems, facts
    if allowed not in written:
        if any(c.get("status") == "added" for c in (answer or {}).get("clauses") or []):
            return [f"1. the answer has `added` clauses but out/{allowed} is still an exact copy of the checker: "
                    "add the groups with Edit, or give those clauses another status"], facts
        problems, _ = check_answer(answer, old_text, set(), set())
        facts["nothing_added"] = True
        return problems, facts
    # 3. the checker: the existing file with lines added in its own section
    old, new = C.restore_unchanged(old_text.splitlines(), f.read_text().splitlines())
    f.write_text("\n".join(new) + "\n")
    ops = difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
    added_at = {j for t, i1, i2, j1, j2 in ops if t in ("insert", "replace") for j in range(j1, j2)}
    facts["sva_changed"] = sum(t in ("delete", "replace") for t, *_ in ops)
    lost = C.labels_of("\n".join(old)) - C.labels_of("\n".join(new))
    if lost:
        problems.append(f"3. the checker lost these assertions/covers/properties: {', '.join(sorted(lost))}. "
                        "Nothing may be removed or renamed: put them back exactly as they were")
    problems += C.escapes_in(f"out/{allowed}", new, added_at)
    problems += section_problems(module, allowed, old, new, ops, added_at)
    facts["sva_diff"] = list(difflib.unified_diff(old, new, f"a/{sva}", f"b/{sva}", lineterm="", n=2))
    new_text = "\n".join(new)
    new_asserts = labels(new_text, ASSERT_LABEL) - labels(old_text, ASSERT_LABEL)
    new_covers = labels(new_text, COVER_LABEL) - labels(old_text, COVER_LABEL)
    facts["new_asserts"], facts["new_covers"] = sorted(new_asserts), sorted(new_covers)
    found, pairs = check_answer(answer, old_text, new_asserts, new_covers)     # 4
    problems += found
    facts["pairs"] = pairs
    if problems:
        return problems, facts
    # the repository's files may use CRLF (a Windows checkout): the file goes
    # back with the endings of the checker it replaces
    if b"\r\n" in (REPO / sva).read_bytes():
        f.write_bytes(f.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    # 5. lint and 6. the testbench, on a scratch tree with the real RTL
    C.overlay(tree, agent, module, sva)
    # the scratch tree sits inside the repository: without a ceiling, sv_lint's
    # git rev-parse finds the real repository and lints its checker, not this one
    lint = subprocess.run([sys.executable, "verif_automation/tools/lint/sv_lint.py", str(sva)], cwd=tree,
                          capture_output=True, text=True,
                          env={**os.environ, "GIT_CEILING_DIRECTORIES": str(tree.parent)})
    facts["lint"] = (lint.stdout + lint.stderr).strip()[-1500:]
    if lint.returncode:
        hits = [l.strip() for l in (lint.stdout + lint.stderr).splitlines()
                if re.search(r"\.sv:\d+:", l) or re.search(r"^\s*\w+\s+error\s+[1-9]", l)]
        problems.append("5. make lint refuses it:\n" + "\n".join(hits[:20] or [facts["lint"]]))
        return problems, facts
    build = tree / "build" / "baseline"
    status, secs, detail, _ = C.sim(module, tree, build)
    after = sim_result(module, build)
    facts.update(baseline=status, baseline_detail=detail, verdict=after["verdict"],
                 asserts_before=before.get("asserts"), asserts_after=after["asserts"],
                 covers_before=sum(h > 0 for h in before["covers"].values()), covers_total_before=len(before["covers"]),
                 covers_after=sum(h > 0 for h in after["covers"].values()), covers_total_after=len(after["covers"]))
    # a suite whose baseline already has a zero-hit cover reads INCONCLUSIVE
    # before the agent: there the per-label checks below are what decide
    ok = ("PASS",) if before.get("verdict") == "PASS" else ("PASS", "INCONCLUSIVE")
    if status != "survived" or after["verdict"] not in ok:
        problems.append(f"6. the testbench does not pass on the real RTL with the new checker: verdict "
                        f"{after['verdict']} ({status}{': ' + detail if detail else ''}), was {before.get('verdict')} "
                        "before" + ("\n" + C.why_failed(build) if status != "survived" else
                                    ": a cover at zero hits (see the per-label checks, 7.)"))
    found, warnings, hits = coverage(before, after, new_asserts, new_covers, pairs)     # 7
    problems += found
    facts["warnings"], facts["cover_hits"] = warnings, hits
    return problems, facts


def latest(module, name=None):

    """Purpose: The scratch run folder of a module: the one named, else the newest."""
    runs = sorted((WORK / module).glob("*_expand_checkers")) if (WORK / module).exists() else []
    if name:
        runs = [r for r in runs if r.name == name or r.name.startswith(name)]
    if not runs:
        sys.exit(f"{module}: no checker-expansion run in {WORK / module}" + (f" named {name}" if name else ""))
    return runs[-1]


def sha_file(path):

    """Purpose: The hash of one file, to see whether the checker moved under a run."""
    return hashlib.sha256((REPO / path).read_bytes()).hexdigest()


def do_run(args):

    """
    Purpose: Ask the agent to expand the module's checker against its
             contract, gate the result, keep the run record and the evidence.
    """
    keep = not args.no_record and not args.dry_run
    for module in args.modules.split(","):
        if R.target_of(module)[0] in C.NO_SVA_TARGETS:
            sys.exit(f"{module}: its testbench ({R.target_of(module)[0]}) binds no checkers, so a new check is "
                     "never run - set CLOSE_TARGET=tb_top_cocotb in the environment for pmic_top's cocotb suite")
        contract, crec = contract_of(module)
        stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
        run_dir = WORK / module / f"{stamp}_expand_checkers"
        agent, tree, sva, tb = prepare(module, run_dir, contract)
        rec_dir = run_dir / "record"
        (rec_dir / "attempts").mkdir(parents=True)
        C.write_settings(agent / "settings.json", agent, REPO)
        cmd = agent_command(args.model, args.effort, agent / "settings.json")
        (rec_dir / "command.txt").write_text(" ".join(c if " " not in c and "{" not in c else repr(c) for c in cmd)
                                             + f"   < attempts/NN_prompt.txt   (run in {agent})\n")
        if args.dry_run:
            (rec_dir / "attempts" / "01_prompt.txt").write_text(prompt_for(module, agent, sva, tb, []))
            print(f"{module}: dry run - prompt and command in {rec_dir}")
            continue
        before_hash = C.sha_tree("rtl-systemverilog", "sva", "tb")
        before = before_run(module, run_dir, tree)
        if before["status"] != "survived":
            sys.exit(f"{module}: the testbench does not pass with the unchanged checker ({before['status']}: "
                     f"{before['detail']}) - nothing can be measured against it")
        failures, facts, answer, models, spend = [], {}, None, set(), []
        for attempt in range(1, MAX_ATTEMPTS + 1):
            seed_out(agent, sva)
            prompt = prompt_for(module, agent, sva, tb, failures)
            (rec_dir / "attempts" / f"{attempt:02d}_prompt.txt").write_text(prompt)
            print(f"{module}: asking for the checks its contract is missing (attempt {attempt}) ...", flush=True)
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
            failures, facts = gate(module, agent, tree, sva, before_hash, before, answer)
            (rec_dir / "attempts" / f"{attempt:02d}_gate.json").write_text(
                json.dumps({"problems": failures, "facts": facts}, indent=1) + "\n")
            print("    gate: " + ("passed" if not failures else f"{len(failures)} problem(s)"), flush=True)
            for x in failures:
                print("      - " + "\n        ".join(x.splitlines()[:6]), flush=True)
            if not failures:
                break
        facts["spend"] = spend
        passed = answer is not None and not failures
        summary = finish(module, run_dir, rec_dir, agent, answer, facts, failures, passed, models, before,
                         sha_file(sva))
        if keep:
            clauses = (answer or {}).get("clauses") or []
            header = {"date": datetime.date.today().isoformat(), "commit": C._commit(), "task": "expand_checkers",
                      "agent": "the agent, non-interactive, writes only out/ in a scratch folder",
                      "models": sorted(models)}
            dest = T.save_evidence(rec_dir, header,
                                   f"the contract of `{module}` (extracted at {crec['extracted']['commit']}), its "
                                   "checker and testbench, the shared checker helpers; no RTL",
                                   f"{len(clauses)} clauses: {sum(c['status'] == 'added' for c in clauses)} added, "
                                   f"{sum(c['status'] == 'already_checked' for c in clauses)} already checked, "
                                   f"{sum(c['status'] not in ('added', 'already_checked') for c in clauses)} other; "
                                   f"files in scratch run {run_dir.name}",
                                   "deterministic: only allowed paths written, repository unchanged, no escape "
                                   "constructs, an edit only adds, the answer matches the file, lint clean, "
                                   "testbench verdict PASS on the real RTL, every new cover hit, no cover lost, "
                                   "assertions armed up by the number added")
            shutil.copytree(agent / "out", dest / "out", dirs_exist_ok=True)
            shutil.copy2(contract, dest / "contract.json")
            st = json.loads((run_dir / "state.json").read_text())
            st["evidence"] = str(dest)
            (run_dir / "state.json").write_text(json.dumps(st, indent=1) + "\n")
        print(summary)


def finish(module, run_dir, rec_dir, agent, answer, facts, failures, passed, models, before, sva_sha):

    """
    Purpose: Write the run's summary.md and the state file the later steps
             read. Returns the text to print.
    """
    clauses = (answer or {}).get("clauses") or []
    lines = [f"# Contract expansion for `{module}` - {datetime.date.today().isoformat()} - commit {C._commit()}", "",
             f"Scratch run: `{run_dir.name}`. Models: {', '.join(sorted(models)) or 'not reported'}. "
             f"Gate: **{'passed' if passed else 'FAILED'}**.", "",
             "| Clause | Source | Status | Existing | Added |", "|---|---|---|---|---|"]
    for c in clauses:
        lines.append(f"| {c['id']} | {c.get('source', '')} | {c['status']} | {', '.join(c.get('existing') or []) or '-'} | "
                     f"{', '.join((c.get('added_asserts') or []) + (c.get('added_covers') or [])) or '-'} |")
    for c in clauses:
        lines += ["", f"- {c['id']}: \"{' '.join(c['text'].split())}\" - {c.get('approach', '')}"]
    if facts.get("cover_hits"):
        lines += ["", "## New covers on the real RTL", "", "| Cover | Hits |", "|---|---:|"] + [
            f"| {c} | {h} |" for c, h in facts["cover_hits"].items()]
    if facts.get("asserts_after") is not None:
        lines += ["", f"Assertions armed: {facts.get('asserts_before')} before, {facts['asserts_after']} after. "
                      f"Covers hit: {facts.get('covers_before')} of {facts.get('covers_total_before')} before, "
                      f"{facts.get('covers_after')} of {facts.get('covers_total_after')} after. "
                      f"Testbench verdict: {facts.get('verdict')} (was {before.get('verdict')})."]
    if facts.get("nothing_added"):
        lines += ["", "The agent added nothing: every clause has a status other than `added`."]
    for w in facts.get("warnings") or []:
        lines += ["", f"Warning: {w}"]
    if facts.get("sva_changed"):
        lines += ["", f"## The checker changes {facts['sva_changed']} existing place(s) - needs `APPROVE_EDITS=1` "
                      "to promote", ""]
        lines += [f"- `{e['file']}`: {e['why']}" for e in (answer or {}).get("edits_to_existing", [])]
    if facts.get("sva_diff"):
        lines += ["", "## Checker additions", "", "```diff", *facts["sva_diff"], "```"]
    if answer and (answer.get("pkg_request") or facts.get("pkg_request")):
        lines += ["", "## Request for a sva_pkg helper or dut_ port - nothing was changed, the designer decides", "",
                  answer.get("pkg_request") or facts["pkg_request"]]
    if answer and answer.get("note"):
        lines += ["", f"Agent's note: {answer['note']}"]
    if failures:
        lines += ["", "## Gate failures", ""] + [f"- {x}" for x in failures]
    if facts.get("spend"):
        lines += ["", "Agent use (API-equivalent cost, a subscription is not billed per token): " + "; ".join(
            f"attempt {x['attempt']}: {x['turns']} turns, {x['tokens_in']} in / {x['tokens_out']} out, "
            f"${x['cost_usd']}" for x in facts["spend"])]
    (rec_dir / "summary.md").write_text("\n".join(lines) + "\n")
    (run_dir / "state.json").write_text(json.dumps(
        {"module": module, "gate_passed": passed, "sva_sha": sva_sha,
         "facts": {k: v for k, v in facts.items() if k != "sva_diff"},
         "needs_approval": bool(facts.get("sva_changed"))}, indent=1) + "\n")
    n = {s: sum(c["status"] == s for c in clauses) for s in ("added",) + STATUSES}
    head = lines[:4] + [", ".join(f"{k}: {v}" for k, v in n.items() if v) or "no clauses answered"]
    nxt = (f"next: make expand_show MODULE={module}, then make expand_promote MODULE={module}" if passed else
           f"the gate failed: the problems are in {rec_dir / 'summary.md'} (Gate failures). Run make expand again, "
           f"or fix the files in {agent / 'out'} by hand and run make expand_recheck MODULE={module}")
    return "\n".join(head) + f"\nrun record: {rec_dir}\n{nxt}"


def do_recheck(args):

    """
    Purpose: Run the gate again on a scratch run's out/ folder, with no AI
             call - after the designer has fixed a file by hand, or after the
             gate itself changed. The run's state and summary are updated.
    """
    module = args.modules
    run_dir = latest(module, args.run)
    rec_dir = run_dir / "record"
    answer = json.loads((rec_dir / "answer.json").read_text()) if (rec_dir / "answer.json").exists() else None
    if answer is None:
        sys.exit(f"{run_dir.name} has no answer to check the file against")
    agent, tree, sva, _ = C.prepare_tree(module, run_dir)
    before = before_run(module, run_dir, tree)
    problems, facts = gate(module, agent, tree, sva, C.sha_tree("rtl-systemverilog", "sva", "tb"), before, answer)
    finish(module, run_dir, rec_dir, agent, answer, facts, problems, not problems, set(), before, sha_file(sva))
    print("gate: " + ("passed" if not problems else "FAILED"))
    for x in problems:
        print(f"  - {x}")
    for w in facts.get("warnings") or []:
        print(f"  warning: {w}")
    if not problems:
        print(f"next: make expand_show MODULE={module} RUN={run_dir.name}")


def do_load(args):

    """
    Purpose: Rebuild a scratch run from a run kept in evidence/ai_runs/ - the
             files the agent wrote and its answer - with no AI call, so a run
             made on another machine can be gated and promoted here. The
             gate runs at once (expand_recheck), against the contract at HEAD.
    """
    module = args.modules
    ev = REPO / "verif_automation" / "evidence" / "ai_runs" / args.source
    if not (ev / "out").is_dir() or not (ev / "answer.json").exists():
        sys.exit(f"{ev} holds no checker-expansion run (out/ and answer.json)")
    if (ev / "contract.json").exists() and json.loads((ev / "contract.json").read_text()).get("unit") != module:
        sys.exit(f"{ev.name} is not a run for {module}")
    contract, _ = contract_of(module)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    run_dir = WORK / module / f"{stamp}_expand_checkers"
    agent, _, _, _ = prepare(module, run_dir, contract)
    shutil.copytree(ev / "out", agent / "out", dirs_exist_ok=True)
    (run_dir / "record").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ev / "answer.json", run_dir / "record" / "answer.json")
    print(f"loaded {ev.name} into {run_dir.name}")
    args.run = run_dir.name
    do_recheck(args)


def do_show(args):

    """Purpose: Print the run's summary and the new checker, for the designer to read."""
    run_dir = latest(args.modules, args.run)
    if (run_dir / "record" / "summary.md").exists():
        print((run_dir / "record" / "summary.md").read_text())
    for f in sorted((run_dir / "agent" / "out").rglob("*")):
        if f.is_file():
            print(f"----- out/{f.relative_to(run_dir / 'agent' / 'out')} -----")
            print(f.read_text())


def do_promote(args):

    """
    Purpose: The designer's step: copy the expanded checker from the scratch
             run into sva/. Refuses unless the gate passed, the run wrote a
             checker, and the checker in sva/ is still the one the run
             started from. Commits nothing.
    """
    module = args.modules
    run_dir = latest(module, args.run)
    state = json.loads((run_dir / "state.json").read_text())
    if not state["gate_passed"]:
        sys.exit("promote needs a run that passed the gate (make expand_recheck after a fix)")
    sva, _ = C.module_files(module)
    new = run_dir / "agent" / "out" / "sva" / sva.name
    if not new.exists():
        sys.exit(f"{run_dir.name} added nothing to the checker: nothing to promote")
    if state.get("sva_sha") and state["sva_sha"] != sha_file(sva):
        sys.exit(f"{sva} has changed since the run was gated: run make expand_recheck MODULE={module} first")
    if state.get("needs_approval") and not args.approve_edits:
        sys.exit(f"the run changes existing lines of {sva} (see make expand_show). Read the diff, then promote "
                 "with APPROVE_EDITS=1")
    shutil.copy2(new, REPO / sva)
    print(f"promoted: {sva}")
    print(f"now run the module's testbench on the real tree (make -C sim tb_{module}) and review with git diff; "
          "nothing is committed")


def main():

    """Purpose: The steps of the flow."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="step", required=True)
    for name in ("run", "load", "recheck", "show", "promote"):
        s = sub.add_parser(name)
        s.add_argument("--modules", required=True, help="the module")
        s.add_argument("--run", help="a scratch run's name (default: the newest)")
        s.add_argument("--no-record", action="store_true")
        if name == "run":
            s.add_argument("--model")
            s.add_argument("--effort", choices=T.EFFORTS)
            s.add_argument("--dry-run", action="store_true")
        if name == "load":
            s.add_argument("--from", dest="source", required=True, help="the run's folder in evidence/ai_runs/")
        if name == "promote":
            s.add_argument("--approve-edits", action="store_true")
    args = ap.parse_args()
    {"run": do_run, "load": do_load, "recheck": do_recheck, "show": do_show, "promote": do_promote}[args.step](args)


if __name__ == "__main__":
    main()
