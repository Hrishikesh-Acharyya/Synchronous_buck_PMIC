#!/usr/bin/env python3
#
# Filename:         evidence.py
#
# File Description: The readers of the traceability matrix: one function per
#                   kind of record the matrix is built from, each returning
#                   plain data and noting every file it read (INPUTS), so
#                   the matrix can name and hash each of its inputs and say
#                   which are older than the code they describe.
#
#                   Requirement sources:
#                     contracts      every module's contract at HEAD,
#                                    extracted in memory with the contract
#                                    extractor (nothing is written to
#                                    build/contract/), and the commit
#                                    build/contract/ was last extracted at
#                     shadow_runs    the clause tables of the shadow-model
#                                    runs (evidence/ai_runs/*shadow_model*)
#                     expand_runs    the clause tables of the
#                                    expand_checkers runs
#                     readme         the statements of the README's Digital
#                                    Supervisor section, for the system
#                                    requirements
#                     change_requests  evidence/rtl_change_requests.md, R1-R6
#                   Verification evidence:
#                     checkers       every checker in sva/: its PAC groups
#                                    with their header tags and section, and
#                                    every labelled assertion and cover
#                     letter_ids     the reg_file letter ids (contract A1 ..
#                                    G1, F5, F6) the checker and tests cite
#                     mutation       the mutation records (evidence/mutation)
#                     regression     the newest regression results under
#                                    TBBUILD: verdict, cover hits, armed
#                                    assertions, per testbench
#                     tests          the unit and integration testbenches
#                                    with their check() labels, and the
#                                    cocotb tests with their Purpose text
#                     fcov_bins      the functional coverage bins of the two
#                                    cocotb suites, with the soak's hits
#                     close_gaps_runs  the gap-closure runs: gap group ->
#                                    mutants and gap group -> closing checks
#                     mine_runs      the trace-mining judgement runs: each
#                                    candidate's verdict, rule and property
#                     lint           the newest lint report
#
#                   Nothing here writes a file or runs a simulation.
#
#                   Usage: imported by seed.py and trace_matrix.py;
#                   `evidence.py` alone prints what each reader found.
#
# Global variables: REPO, VA, EVID, RUNS, TBBUILD, INPUTS - see below

import glob
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "common"))
sys.path.insert(0, str(HERE.parent / "contract"))
sys.path.insert(0, str(HERE.parent / "mutation"))
import schema as S  # noqa: E402
import svparse  # noqa: E402
import extract_contract as XC  # noqa: E402
import record as REC  # noqa: E402
import run_mutation as RM  # noqa: E402

# REPO: the repository root
REPO = XC.REPO
# VA: verif_automation/
VA = REPO / "verif_automation"
# EVID / RUNS: the evidence folder and its AI-run folders
EVID = VA / "evidence"
RUNS = EVID / "ai_runs"
# TBBUILD: where sim/ writes the regression's build folders (outside the
#          repository, as the mutation runner has it)
TBBUILD = pathlib.Path(os.environ.get("TBBUILD") or pathlib.Path.home() / "build" / "sync_buck")
# INPUTS: every file a reader read: path -> {sha1, bytes, mtime}; filled as
#         the readers run, so the matrix can list and hash its inputs
INPUTS = {}
# STRIP: comments and strings, for blanking them out of SystemVerilog code
STRIP = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"', re.S)
# GROUP_RX: the header line of a PAC group's Purpose block - its name and
#           the tag in brackets after it, which may run over two lines
GROUP_RX = re.compile(r"Purpose:\s*PAC\(Property,\s*Assertion,\s*Cover\)\s*"
                      r"(?P<name>(?:Gap closure group|Gap group|Group)\s+\w+)\s*(?:\((?P<tag>[^)]*)\))?\s*:", re.S)
# LABEL_RX: a labelled assertion or cover in code (comments blanked first)
LABEL_RX = re.compile(r"\b([A-Za-z_]\w*)\s*:\s*(assert|cover)\s+property\b")
# LETTER_RX: a citation of the reg_file letter ids, "contract A1", "contract
#            C2-C4, C6, C7", "contract B1, B3"
LETTER_RX = re.compile(r"\bcontract\s+((?:[A-G]\d+(?:\s*-\s*[A-G]?\d+)?)(?:\s*(?:,|and)\s*[A-G]\d+(?:\s*-\s*[A-G]?\d+)?)*)")


def note_input(path):

    """
    Purpose: Record one file read, with its hash, size and modification
             time, and return its text. Paths inside the repository are kept
             relative to it; the regression's are kept under $TBBUILD.
    """
    p = pathlib.Path(path)
    data = p.read_bytes()
    try:
        key = str(p.resolve().relative_to(REPO))
    except ValueError:
        try:
            key = "$TBBUILD/" + str(p.resolve().relative_to(TBBUILD.resolve()))
        except ValueError:
            key = str(p)
    INPUTS[key] = {"sha1": hashlib.sha1(data).hexdigest(), "bytes": len(data), "mtime": int(p.stat().st_mtime)}
    return data.decode("utf-8", errors="replace")


def read_json(path):

    """Purpose: A JSON file, noted as an input."""
    return json.loads(note_input(path))


def git(*args):

    """Purpose: The output of one git command in the repository, stripped."""
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()


def head():

    """Purpose: The short hash of HEAD."""
    return git("rev-parse", "--short", "HEAD") or "unknown"


def same_commit(a, b):

    """Purpose: True when two commit hashes, of any length, name the same commit."""
    return bool(a and b) and (a.startswith(b) or b.startswith(a))


def last_change(path):

    """
    Purpose: (short commit, commit time as epoch seconds) of the newest
             commit that touched a repository path, or ("", 0).
    """
    out = git("log", "-1", "--format=%h %ct", "--", str(path))
    if not out:
        return "", 0
    h, t = out.split()
    return h, int(t)


def changed_since(commit, path):

    """
    Purpose: True when a repository path has changed between a commit and
             HEAD, or is changed in the working tree.
    """
    if not commit:
        return True
    diff = subprocess.run(["git", "diff", "--quiet", commit, "--", str(path)], cwd=REPO).returncode
    return diff != 0


def run_order(folder):

    """
    Purpose: The sort key of an AI-run folder, <date>_<task>[_<n>]: date,
             then n (the first run of a day has none and counts as 1).
    """
    name = pathlib.Path(folder).name
    m = re.match(r"^(\d{4}-\d{2}-\d{2})_.*?(?:_(\d+)p?)?$", name)
    return (m.group(1), int(m.group(2) or 1)) if m else (name, 0)


# ---------------------------------------------------------------- contracts

def contracts():

    """
    Purpose: Every module's and the package's contract, extracted at HEAD in
             memory with the contract extractor's own code - so the quotes
             are checked against what the RTL says now, not against an
             older extraction. Returns {unit: record}; each record carries
             the file's last commit and whether it has uncommitted changes.
    """
    out = {}
    for rel in XC.sources([]):
        note_input(REPO / rel)
        src = svparse.parse(str(REPO / rel))
        for unit in src.units:
            rec = XC.contract(src, unit, rel)
            rec["last_change"] = last_change(rel)[0]
            rec["dirty"] = bool(git("status", "--porcelain", "--", rel))
            out[unit.name] = rec
    return out


def contract_extraction():

    """
    Purpose: The commit each unit's contract in build/contract/ was last
             extracted at ({unit: commit}), the stamp the AI steps compare
             with HEAD. Empty when make contract has not been run.
    """
    out = {}
    for f in sorted((VA / "build" / "contract").glob("*.json")):
        rec = read_json(f)
        out[rec.get("unit", f.stem)] = str((rec.get("extracted") or {}).get("commit", ""))
    return out


def contract_text(rec, source):

    """
    Purpose: The contract text a requirement's source names: the
             description (also for a regmap: row, which is part of it), a
             port's or a parameter's description. None when the source names
             nothing in the contract.
    """
    if source == "description" or source.startswith("regmap:"):
        return rec.get("description", "")
    kind, _, name = source.partition(":")
    items = {"port": rec.get("ports", []), "param": rec.get("parameters", [])}.get(kind)
    if items is None:
        return None
    for it in items:
        if it["name"] == name:
            return it.get("description", "")
    return None


def quote_present(rec, source, quote):

    """
    Purpose: True when the quote, whitespace-normalised, is found in the
             contract text its source names.
    """
    text = contract_text(rec, source) if rec else None
    return text is not None and S.normalise(quote) in S.normalise(text)


# ---------------------------------------------------------------- AI-run clause tables

def _summary_facts(folder):

    """
    Purpose: What a run's summary.md states in its first lines: the module
             (in backquotes in the title), the date and commit of the title,
             whether the gate passed, and the harness line of a shadow run.
    """
    f = folder / "summary.md"
    if not f.exists():
        return {}
    text = note_input(f)
    first = text.splitlines()[0] if text else ""
    m = re.search(r"`(\w+)`\s*-\s*(\d{4}-\d{2}-\d{2})\s*-\s*commit\s+(\w+)", first)
    g = re.search(r"Gate:\s*\*\*(\w+)\*\*", text)
    h = re.search(r"Harness:\s*seeds?\s+(\d+)\s+to\s+(\d+),\s*(\d+)\s+clocks each,\s*(\d+)\s+values compared", text)
    out = {"unit": m.group(1) if m else "", "date": m.group(2) if m else "", "commit": m.group(3) if m else "",
           "gate": g.group(1) if g else "none"}
    if h:
        out["harness"] = {"seeds": int(h.group(2)) - int(h.group(1)) + 1, "clocks": int(h.group(3)),
                          "values": int(h.group(4))}
    return out


def _clause_runs(task):

    """
    Purpose: The runs of one clause-table task (shadow_model,
             expand_checkers), oldest first, each with its unit, the commit
             its contract was extracted at, its gate and its clauses.
    """
    out = []
    for d in sorted(RUNS.glob(f"*_{task}*"), key=run_order):
        if not (d / "answer.json").exists():
            continue
        ans = read_json(d / "answer.json")
        con = read_json(d / "contract.json") if (d / "contract.json").exists() else {}
        facts = _summary_facts(d)
        run = {"folder": d.name, "unit": con.get("unit") or facts.get("unit", ""),
               "contract_commit": str((con.get("extracted") or {}).get("commit", "")) or facts.get("commit", ""),
               "gate": facts.get("gate", "none"), "clauses": ans.get("clauses", []),
               "divergences": len(ans.get("divergences") or [])}
        if "harness" in facts:
            run["harness"] = facts["harness"]
        if (d / "divergences.md").exists():
            run["agrees"] = "No divergences" in note_input(d / "divergences.md")
        out.append(run)
    return out


def shadow_runs():

    """Purpose: Every shadow-model run's clause table, oldest first (_clause_runs)."""
    return _clause_runs("shadow_model")


def expand_runs():

    """Purpose: Every expand_checkers run's clause table, oldest first (_clause_runs)."""
    return _clause_runs("expand_checkers")


def latest_per_unit(runs, gated=True):

    """
    Purpose: The newest run of each unit ({unit: run}), only runs whose gate
             passed when gated is set.
    """
    out = {}
    for r in runs:
        if gated and r["gate"] != "passed":
            continue
        out[r["unit"]] = r
    return out


def close_gaps_runs():

    """
    Purpose: Every gap-closure run whose gate passed: the module, and per
             gap group the designer's gap text, the mutants in it, the
             outcome and the checks the agent named (its last answer).
    """
    out = []
    for d in sorted(RUNS.glob("*_close_gaps*"), key=run_order):
        facts = _summary_facts(d)
        if facts.get("gate") != "passed" or not (d / "gaps.json").exists():
            continue
        gaps = read_json(d / "gaps.json")
        answers = sorted((d / "attempts").glob("*_response.json")) if (d / "attempts").exists() else []
        groups = {}
        if answers:
            so = read_json(answers[-1]).get("structured_output") or {}
            groups = {g.get("group"): g for g in so.get("groups", [])}
        rows = []
        for g in gaps:
            a = groups.get(g.get("group"), {})
            rows.append({"group": g.get("group"), "missing": g.get("missing", ""),
                         "mutants": [m["id"] for m in g.get("mutants", [])],
                         "outcome": a.get("outcome", ""), "checks": a.get("checks", [])})
        out.append({"folder": d.name, "unit": facts.get("unit", ""), "commit": facts.get("commit", ""),
                    "groups": rows})
    return out


def mine_runs():

    """
    Purpose: Every trace-mining judgement run: the module, the gate's kept
             candidates, and every candidate and anomaly with its verdict,
             mined rule, support, the property's name and its purpose text.
    """
    out = []
    for d in sorted(RUNS.glob("*_mine_traces*"), key=run_order):
        if not (d / "answer.json").exists():
            continue
        ans = read_json(d / "answer.json")
        gate = read_json(d / "gate.json") if (d / "gate.json").exists() else {}
        cand = read_json(d / "candidates.json") if (d / "candidates.json").exists() else {}
        con = read_json(d / "contract.json") if (d / "contract.json").exists() else {}
        mined = {}
        for prefix, key in (("M", "candidates"), ("N", "anomalies")):
            for i, c in enumerate(cand.get(key, [])):
                mined[f"{prefix}{i + 1}"] = c
        items = []
        for c in ans.get("candidates", []) + ans.get("anomalies", []):
            m = mined.get(c.get("id"), {})
            items.append({"id": c.get("id"), "verdict": c.get("verdict"), "name": c.get("name", ""),
                          "purpose": c.get("purpose", ""), "reason": c.get("reason", ""),
                          "existing": c.get("existing", []), "rule": m.get("rule", ""),
                          "template": m.get("template", ""), "support": m.get("support")})
        out.append({"folder": d.name, "unit": con.get("unit") or cand.get("module", ""),
                    "commit": str(cand.get("commit", "")), "kept": gate.get("kept", []),
                    "gate_problems": gate.get("problems", []), "items": items})
    return out


# ---------------------------------------------------------------- checkers

def _blank(text):

    """Purpose: The text with comments and strings blanked to spaces, newlines kept."""
    return STRIP.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def _tag_ids(tag):

    """
    Purpose: What a PAC group's header tag cites: contract clauses (C<n>,
             per expand_checkers run), trace-mined candidates (M<n>) and
             anomalies (N<n>), gap groups (numbers) and reg_file letter ids.
    """
    t = S.normalise(tag)
    out = {"clauses": [], "mined": [], "anomalies": [], "gap_groups": [], "letters": []}
    if re.search(r"\bcontract clauses?\b", t):
        out["clauses"] = re.findall(r"\bC\d+\b", t)
    elif re.search(r"\bcontract\b", t):
        out["letters"] = expand_letters(t)
    out["mined"] = re.findall(r"candidate\s+(M\d+)", t)
    out["anomalies"] = re.findall(r"anomaly\s+(N\d+)", t)
    m = re.search(r"gap groups?\s+([\d,\s and]+)", t)
    if m:
        out["gap_groups"] = [int(n) for n in re.findall(r"\d+", m.group(1))]
    return out


def expand_letters(text):

    """
    Purpose: The reg_file letter ids a "contract ..." citation names, ranges
             written out: "contract C2-C4, C6" gives C2, C3, C4, C6.
    """
    out = []
    for m in LETTER_RX.finditer(text):
        for part in re.split(r"\s*(?:,|and)\s*", m.group(1)):
            r = re.match(r"([A-G])(\d+)(?:\s*-\s*([A-G])?(\d+))?$", part.strip())
            if not r:
                continue
            if r.group(4):
                out += [f"{r.group(1)}{n}" for n in range(int(r.group(2)), int(r.group(4)) + 1)]
            else:
                out.append(f"{r.group(1)}{r.group(2)}")
    return out


def checker_files():

    """Purpose: {module: path} of every module's checker, sva/*/<module>_sva.sv."""
    return {p.name[:-len("_sva.sv")]: p for p in sorted((REPO / "sva").glob("*/*_sva.sv"))}


def checker(path):

    """
    Purpose: One checker read into its PAC groups. Each group has its
             number or name, its header tag and what the tag cites, the
             section it sits in (handwritten, gap_closure,
             contract_extracted, trace_mined - from the section banner or
             "// Gap closure" line above it, or a gap tag in its own
             header), its Purpose text, its first line, and the assertions
             and covers labelled inside it. Labels outside every group are
             kept with group None.
    """
    text = note_input(path)
    code = _blank(text)
    line_of = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            line_of.append(i + 1)

    def line(off):
        lo, hi = 0, len(line_of) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if line_of[mid] <= off:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    markers = []
    for m in re.finditer(r"^Section:\s*(.+)$", text, re.M):
        title = m.group(1).upper()
        kind = "contract_extracted" if "CONTRACT" in title else "trace_mined" if "TRACE" in title else "other"
        markers.append((m.start(), kind))
    for m in re.finditer(r"^// Gap closure:.*$", text, re.M):
        markers.append((m.start(), "gap_closure"))
    markers.sort()
    starts = []
    for m in GROUP_RX.finditer(text):
        open_at = text.rfind("/*", 0, m.start())
        body_end = text.find("*/", m.end())
        starts.append((open_at, m, text[m.end():body_end if body_end > 0 else m.end()]))
    bounds = sorted([s[0] for s in starts] + [mk[0] for mk in markers] + [len(text)])
    groups = []
    for open_at, m, body in starts:
        end = next(b for b in bounds if b > open_at)
        section = "handwritten"
        for off, kind in markers:
            if off < open_at:
                section = kind
        tag = S.normalise(m.group("tag") or "")
        name = S.normalise(m.group("name"))
        if section in ("handwritten", "other") and (re.search(r"gap group", tag) or name.startswith("Gap")):
            section = "gap_closure"
        groups.append({"name": name, "tag": tag, "cites": _tag_ids(tag), "section": section,
                       "purpose": S.normalise(body), "line": line(open_at), "span": (open_at, end),
                       "asserts": [], "covers": []})
    labels = {"assert": {}, "cover": {}}
    for m in LABEL_RX.finditer(code):
        kind, label, off = m.group(2), m.group(1), m.start()
        labels[kind][label] = line(off)
        g = next((g for g in groups if g["span"][0] <= off < g["span"][1]), None)
        if g is not None:
            g[kind + "s"].append(label)
    for g in groups:
        del g["span"]
    grouped = {lb for g in groups for lb in g["asserts"] + g["covers"]}
    loose = sorted(set(labels["assert"]) | set(labels["cover"]) - grouped)
    return {"file": str(pathlib.Path(path).relative_to(REPO)), "groups": groups, "asserts": labels["assert"],
            "covers": labels["cover"], "ungrouped": [lb for lb in loose if lb not in grouped]}


def checkers():

    """Purpose: {module: checker(...)} for every module's checker."""
    return {m: checker(p) for m, p in checker_files().items()}


def letter_ids():

    """
    Purpose: Every reg_file letter id cited in the reg_file checker or the
             host_if cocotb tests, with where: {id: [{file, line, what}]},
             what being the PAC group or the test function. These ids are
             defined nowhere in the tree or its history.
    """
    out = {}
    sva = REPO / "sva" / "telemetry" / "reg_file_sva.sv"
    test = REPO / "tb" / "telemetry" / "host_if" / "test_host_if.py"
    for path in (sva, test):
        if not path.exists():
            continue
        text = note_input(path)
        lines = text.splitlines()
        joined = "\n".join(lines)
        for m in LETTER_RX.finditer(joined):
            n = joined.count("\n", 0, m.start()) + 1
            # the group or test the citation sits in: the nearest header above it
            ctx = ""
            for k in range(n - 1, -1, -1):
                g = GROUP_RX.search(lines[k] + " " + (lines[k + 1] if k + 1 < len(lines) else ""))
                if g:
                    ctx = S.normalise(g.group("name"))
                    break
                d = re.match(r"\s*async def (\w+)", lines[k])
                if d:
                    ctx = d.group(1)
                    break
            for lid in expand_letters(m.group(0)):
                out.setdefault(lid, []).append({"file": str(path.relative_to(REPO)), "line": n, "what": ctx})
    return out


# ---------------------------------------------------------------- mutation

def mutation():

    """
    Purpose: Every module's mutation record, read into the present state of
             each mutant: its state (record.state, or withdrawn), the
             designer's newest decision, whether it is AI-written, and for a
             killed mutant the assertions and tests that failed on it, with
             the testbench targets of the run that killed it. Also the
             record's present counts and the commit of its newest mutation
             run.
    """
    out = {}
    for f in sorted((EVID / "mutation").glob("*.json")):
        rec = read_json(f)
        targets = {r["n"]: sorted((r.get("baseline") or {}).keys()) for r in rec.get("runs", [])}
        mutants = {}
        for key, e in rec.get("mutants", {}).items():
            state = "withdrawn" if e.get("withdrawn") else REC.state(e)
            last = next((o for o in reversed(e.get("outcomes", [])) if o["status"] != "error"), None)
            kb = (last or {}).get("killed_by") or {}
            dec = REC.decision(e)
            mutants[e.get("id", key)] = {
                "key": key, "state": state, "line": e.get("line"), "operator": e.get("operator"),
                "ai": e.get("operator") == "AIM", "description": e.get("description", ""),
                "decision": dec.get("decision") if dec else None,
                "killers": kb.get("assertions", []) if state == "killed" else [],
                "tests": kb.get("tests", []) if state == "killed" else [],
                "run": (last or {}).get("run"), "targets": targets.get((last or {}).get("run"), [])}
        runs = [r for r in rec.get("runs", []) if r.get("kind") == "mutation"]
        c, d = REC.counts(rec)
        out[rec["module"]] = {"file": rec.get("file", ""), "mutants": mutants, "counts": c, "decisions": d,
                              "last_run": {"commit": runs[-1]["commit"], "date": runs[-1]["date"]} if runs else {}}
    return out


# ---------------------------------------------------------------- regression

def regression():

    """
    Purpose: The newest regression results under TBBUILD, per testbench
             build folder ({flow/top: ...}): the verdict line, the hits of
             every cover by checker file ({(file, label): hits}), the
             assertions armed per checker file, the functional-coverage
             summary of a cocotb suite, and the cover file's modification
             time. A testbench with no build folder is simply absent.
    """
    out = {}
    for d in sorted(glob.glob(str(TBBUILD / "*" / "*"))):
        d = pathlib.Path(d)
        if d.parent.name == "mutation" or not (d / "result.tsv").exists():
            continue
        res = note_input(d / "result.tsv").strip().split("\t")
        covers, asserts, fcov, mtime = {}, {}, None, None
        if (d / "covers.tsv").exists():
            for row in note_input(d / "covers.tsv").splitlines():
                f = row.split("\t")
                if len(f) >= 3 and f[1].isdigit():
                    covers[(f[0], f[2])] = covers.get((f[0], f[2]), 0) + int(f[1])
            mtime = int((d / "covers.tsv").stat().st_mtime)
        if (d / "asserts.tsv").exists():
            for row in note_input(d / "asserts.tsv").splitlines():
                f = row.split("\t")
                if len(f) >= 2 and f[1].strip().isdigit():
                    asserts[f[0]] = int(f[1])
        if (d / "fcov.tsv").exists():
            f = note_input(d / "fcov.tsv").split()
            fcov = (int(f[0]), int(f[1])) if len(f) >= 2 and f[0].isdigit() and f[1].isdigit() else None
        out[f"{d.parent.name}/{d.name}"] = {"flow": d.parent.name, "top": d.name,
                                            "verdict": res[2] if len(res) > 2 else "none", "covers": covers,
                                            "asserts": asserts, "fcov": fcov, "covers_mtime": mtime,
                                            "result_mtime": int((d / "result.tsv").stat().st_mtime)}
    return out


def testbench_of(module):

    """
    Purpose: (make target, build folder flow/top) of the testbench the
             mutation runner tests a module with - the regression result
             that speaks for the module's checker.
    """
    target, top = RM.target_of(module)
    return target, f"{RM.FLOWS.get(target, 'sv')}/{top}"


# ---------------------------------------------------------------- tests and bins

# SUITES: the cocotb suites - suite id -> (test file, functional coverage
#         source, soak coverage XML, regression build folder)
SUITES = {
    "host_if": ("tb/telemetry/host_if/test_host_if.py", "tb/telemetry/host_if/functional_coverage.py",
                "tb/telemetry/host_if/soak/functional_coverage.xml", "sv/host_if_tb"),
    "pmic_top_cocotb": ("tb/top/pmic_top/test_pmic_top.py", "tb/top/pmic_top/top_coverage.py",
                        "tb/top/pmic_top/soak/functional_coverage.xml", "sv/pmic_top_cocotb"),
}


def tests():

    """
    Purpose: The test inventory. Unit testbenches (one test each, named
             tb:<top>) with the literal labels of their check() calls; the
             integration testbench tb/pmic_top_tb.v with its check labels;
             each cocotb suite's tests (<suite>:<function>) with their
             Purpose text and any letter ids it cites.
    """
    out = {}
    for p in sorted((REPO / "tb").rglob("*_tb.sv")) + [REPO / "tb" / "pmic_top_tb.v"]:
        if not p.exists() or p.name.startswith("template"):
            continue
        text = note_input(p)
        code = re.sub(r"//[^\n]*|/\*.*?\*/", " ", text, flags=re.S)
        labels = []
        for m in re.finditer(r"\bcheck\s*\(", code):
            args = code[m.end():m.end() + 400]
            lits = re.findall(r'"((?:\\.|[^"\\])*)"', args.split(");")[0])
            if lits:
                labels.append(lits[0])
        top = p.stem
        out[f"tb:{top}"] = {"kind": "integration" if p.suffix == ".v" else "unit", "file": str(p.relative_to(REPO)),
                            "build": f"sv/{top}", "checks": sorted(set(labels))}
    for suite, (test_file, _cov, _xml, build) in SUITES.items():
        p = REPO / test_file
        if not p.exists():
            continue
        text = note_input(p)
        for m in re.finditer(r"@cocotb\.test\([^)]*\)\s*\n\s*async def (\w+)\s*\([^)]*\)\s*:\s*\n(\s*\"\"\"(.*?)\"\"\")?",
                             text, re.S):
            doc = S.normalise(m.group(3) or "")
            out[f"{suite}:{m.group(1)}"] = {"kind": "cocotb", "suite": suite, "file": test_file, "build": build,
                                            "purpose": doc, "line": text.count("\n", 0, m.start()) + 2,
                                            "letters": expand_letters(doc)}
    return out


def fcov_bins():

    """
    Purpose: The functional coverage bins of each cocotb suite, from its
             soak's coverage XML: {path: hits}, the path being the
             coverpoint's name and the bin's label (host_if.threshold.reason
             [accepted]). The coverpoints declared in the suite's coverage
             source are listed too, so a coverpoint missing from the XML
             shows.
    """
    out = {}
    for suite, (_t, cov, xml, _b) in SUITES.items():
        points = []
        if (REPO / cov).exists():
            points = re.findall(r'@Cover(?:Point|Cross)\(\s*"([^"]+)"', note_input(REPO / cov))
        bins = {}
        if (REPO / xml).exists():
            note_input(REPO / xml)
            root = ET.parse(REPO / xml).getroot()
            for el in root.iter():
                if "bin" in el.attrib and "hits" in el.attrib:
                    point = el.attrib.get("abs_name", "").rsplit(".", 1)[0]
                    point = point[len("top."):] if point.startswith("top.") else point
                    bins[f"{point}[{el.attrib['bin']}]"] = int(el.attrib["hits"])
        out[suite] = {"points": points, "bins": bins, "xml": xml}
    return out


# ---------------------------------------------------------------- lint, change requests, README

def lint():

    """
    Purpose: The newest lint report in evidence/lint/: its commit, the file
             count and the errors, warnings and exemptions it counts.
    """
    reports = sorted(p for p in (EVID / "lint").glob("*_lint.txt"))
    if not reports:
        return {}
    text = note_input(reports[-1])
    c = re.search(r"commit\s+(\w+)", text)
    t = re.search(r"(\d+) files - (\d+) errors, (\d+) warnings, (\d+) exempted", text)
    rules = re.findall(r"^\s+([A-Z]\d+)\s+(error|warning)\s+(\d+)\s+(.+)$", text, re.M)
    return {"file": str(reports[-1].relative_to(REPO)), "commit": c.group(1) if c else "",
            "files": int(t.group(1)) if t else None, "errors": int(t.group(2)) if t else None,
            "warnings": int(t.group(3)) if t else None, "exempted": int(t.group(4)) if t else None,
            "rules": {r[0]: {"level": r[1], "found": int(r[2]), "what": r[3].strip()} for r in rules}}


def change_requests():

    """
    Purpose: The RTL change requests (evidence/rtl_change_requests.md), R1 to
             R<n>: {id: {date, origin, files, request, why, status}} - the
             candidates for a waiver.
    """
    p = EVID / "rtl_change_requests.md"
    if not p.exists():
        return {}
    out = {}
    for row in note_input(p).splitlines():
        f = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(f) >= 7 and re.match(r"^R\d+$", f[0]):
            out[f[0]] = dict(zip(("date", "origin", "files", "request", "why", "status"), f[1:7]))
    return out


# README_SECTION: the README section the system requirements come from
README_SECTION = "Digital Supervisor"


def readme():

    """
    Purpose: The statements of the README's Digital Supervisor section, for
             the system requirements: each table row of a body table, each
             bullet, and each sentence of a plain paragraph, with its
             subsection heading and its form (row, bullet, sentence) - the
             text verbatim. Also returns the section's whole text, for
             checking that a quote is still in it.
    """
    text = note_input(REPO / "README.md")
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.startswith("## ") and README_SECTION in ln), None)
    if start is None:
        return [], ""
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    out, heading, para = [], "", []

    def flush():
        if para:
            body = " ".join(para)
            for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`*])", body):
                if s.strip():
                    out.append({"heading": heading, "form": "sentence", "text": s.strip()})
            para.clear()

    in_table = 0
    for ln in lines[start + 1:end]:
        s = ln.strip()
        if s.startswith("### "):
            flush()
            heading, in_table = s[4:].strip(), 0
        elif s.startswith("|"):
            flush()
            in_table += 1
            cells = s.strip("|")
            if in_table > 2 and not re.match(r"^[\s|:-]+$", cells):
                out.append({"heading": heading, "form": "row", "text": cells.strip()})
        elif s.startswith(("- ", "* ")):
            flush()
            in_table = 0
            out.append({"heading": heading, "form": "bullet", "text": s[2:].strip()})
        elif not s or s.startswith(">") or s == "---":
            flush()
            in_table = 0
        else:
            in_table = 0
            para.append(s)
    flush()
    return out, "\n".join(lines[start:end])


def summary():

    """Purpose: A few lines on what each reader found - the evidence inventory."""
    con = contracts()
    sh = shadow_runs()
    ex = expand_runs()
    ck = checkers()
    mu = mutation()
    rg = regression()
    ts = tests()
    fb = fcov_bins()
    mn = mine_runs()
    cg = close_gaps_runs()
    lt = lint()
    cr = change_requests()
    rd, _ = readme()
    li = letter_ids()
    latest = latest_per_unit(sh)
    states = {}
    for m in mu.values():
        for e in m["mutants"].values():
            states[e["state"]] = states.get(e["state"], 0) + 1
    print(f"contracts at HEAD {head()}: {len(con)} units")
    print(f"shadow runs: {len(sh)}; latest gated per unit: {len(latest)} units, "
          f"{sum(len(r['clauses']) for r in latest.values())} clauses")
    print(f"expand_checkers runs: {len(ex)}; latest gated per unit: {len(latest_per_unit(ex))} units, "
          f"{sum(len(r['clauses']) for r in latest_per_unit(ex).values())} clauses")
    print(f"checkers: {len(ck)}; PAC groups {sum(len(c['groups']) for c in ck.values())}; "
          f"assertions {sum(len(c['asserts']) for c in ck.values())}; covers {sum(len(c['covers']) for c in ck.values())}")
    print(f"mutation records: {len(mu)}; " + ", ".join(f"{k} {v}" for k, v in sorted(states.items())))
    print(f"regression builds: {len(rg)}; with cover hits: {sum(1 for r in rg.values() if r['covers'])}")
    print(f"tests: {sum(1 for t in ts.values() if t['kind'] != 'cocotb')} SV testbenches, "
          + ", ".join(f"{s} {sum(1 for t in ts.values() if t.get('suite') == s)}" for s in SUITES))
    print("functional bins: " + ", ".join(f"{s} {len(v['bins'])}" for s, v in fb.items()))
    print(f"trace-mining runs: {len(mn)}; kept {sum(len(r['kept']) for r in mn)}")
    print(f"gap-closure runs (gate passed): {len(cg)}; groups {sum(len(r['groups']) for r in cg)}")
    print(f"lint: {lt.get('file', 'none')} - {lt.get('errors')} errors at {lt.get('commit')}")
    print(f"change requests: {', '.join(sorted(cr))}")
    print(f"README statements: {len(rd)}; reg_file letter ids cited: {', '.join(sorted(li))}")
    print(f"inputs read: {len(INPUTS)}")


if __name__ == "__main__":
    summary()
