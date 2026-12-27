#!/usr/bin/env python3
#
# Filename:         trace_check.py
#
# File Description: The self-check of the traceability matrix (make
#                   trace_check). It checks the requirement tables, the
#                   evidence the matrix is built from, and the matrix
#                   builder itself, and exits non-zero on any error:
#                     schema       every table is well formed
#                                  (schema.validate)
#                     ids          ids are unique across the tables, and
#                                  never reused: every id any committed
#                                  version of a table held is still there,
#                                  with the same quote fingerprint, and
#                                  next_id has never gone down
#                     links        every link target exists (a label in a
#                                  checker, a test, a bin, a shadow run);
#                                  parent and allocated_to name requirements
#                                  that exist, and agree both ways
#                     inputs       every input the readers should read was
#                                  read and stamped with its hash; inputs
#                                  older than what they describe and quotes
#                                  gone from their source are listed as
#                                  warnings (errors with --strict) - the
#                                  matrix builds with them flagged
#                     kills        the kills reconcile with the mutation
#                                  records: killed counts agree with
#                                  record.py and with each <module>.md, and
#                                  every killed mutant is either attributed
#                                  to an assertion, killed by tests alone,
#                                  or named only by labels no checker has
#                     labels       the assertion and cover labels the
#                                  matrix knows equal a fresh token-level
#                                  parse of sva/ (the shared tokeniser,
#                                  not the matrix's own reader)
#                     determinism  two builds of the matrix are
#                                  byte-identical
#                     fixtures     a tiny fake module (fixtures/) whose
#                                  gaps are known in advance: a
#                                  requirement with no assertion, one whose
#                                  assertion killed nothing, one never
#                                  exercised, a stale quote, an
#                                  imported-only link, an orphan assertion,
#                                  an unmapped survivor; then each
#                                  perturbation of the clean requirement
#                                  (drop its link, zero its cover, drop its
#                                  kill, edit its quote, unconfirm its
#                                  link) must move it into its gap; and
#                                  bad tables (a repeated id, a reused id,
#                                  a number past next_id) must be refused
#
#                   Usage: trace_check.py [--strict] [--no-determinism]
#
# Global variables: FIXTURES - see below

import argparse
import copy
import filecmp
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence as E  # noqa: E402
import resolve as RS  # noqa: E402
import schema as S  # noqa: E402
import trace_matrix as TM  # noqa: E402
import svparse  # noqa: E402
import extract_contract as XC  # noqa: E402
import record as REC  # noqa: E402

# FIXTURES: the fake module and its evidence for the fixture checks
FIXTURES = HERE / "fixtures"


class Report:

    """
    Purpose: The findings of one check: errors (the check failed), warnings
             (known and flagged, fatal only with --strict) and notes (what
             was checked, for the summary).
    """

    def __init__(self, name):
        self.name, self.errors, self.warnings, self.notes = name, [], [], []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)

    def note(self, msg):
        self.notes.append(msg)


# ---------------------------------------------------------------- tables

def check_schema(rep, tables, problems):

    """Purpose: Every table well formed."""
    for p in problems:
        rep.error(p)
    n = sum(len(t["requirements"]) for t in tables.values())
    rep.note(f"{len(tables)} tables, {n} requirements, {len(problems)} form problems")


def table_history(rel):

    """
    Purpose: Every committed version of one table, oldest first, as
             (commit, table). A version that is not valid JSON is skipped.
    """
    out = []
    commits = E.git("log", "--reverse", "--format=%h", "--", rel).split()
    for c in commits:
        text = subprocess.run(["git", "show", f"{c}:{rel}"], cwd=E.REPO, capture_output=True, text=True)
        if text.returncode == 0:
            try:
                out.append((c, json.loads(text.stdout)))
            except ValueError:
                pass
    return out


def id_reuse(old, new, where):

    """
    Purpose: The problems of a table against an earlier version of itself:
             an id that was there and is gone (a requirement is retired,
             never deleted), an id whose quote fingerprint changed (a new
             quote takes a new id), and a next_id that went down.
    """
    out = []
    now = {r["id"]: r for r in new.get("requirements", [])}
    for r in old.get("requirements", []):
        rid = r.get("id")
        if rid not in now:
            out.append(f"{where}: {rid} was in the table and is gone - retire it (status retired), never delete")
        elif now[rid].get("fingerprint") != r.get("fingerprint"):
            out.append(f"{where}: {rid} now names another quote - give the new quote a new id, retire the old")
    for p, n in (old.get("next_id") or {}).items():
        if int((new.get("next_id") or {}).get(p, 0)) < int(n):
            out.append(f"{where}: next_id[{p}] went down from {n} to {(new.get('next_id') or {}).get(p)}")
    return out


def check_ids(rep, tables):

    """Purpose: Ids unique across tables and never reused against any committed version."""
    owner = {}
    for m, t in tables.items():
        for r in t["requirements"]:
            if r["id"] in owner and owner[r["id"]] != m:
                rep.error(f"{r['id']} is in requirements/{owner[r['id']]}.json and requirements/{m}.json")
            owner[r["id"]] = m
    versions = 0
    for f in sorted((E.VA / "requirements").glob("*.json")):
        rel = str(f.relative_to(E.REPO))
        now = json.loads(f.read_text())
        for c, old in table_history(rel):
            versions += 1
            for p in id_reuse(old, now, f"requirements/{f.name} against {c}"):
                rep.error(p)
    retired = sum(1 for t in tables.values() for r in t["requirements"] if r["status"] == "retired")
    rep.note(f"{len(owner)} ids unique; checked against {versions} committed table versions; {retired} retired")


def check_links(rep, tables, res):

    """Purpose: Every link target exists; parent and allocated_to agree."""
    for d in res["dangling"]:
        rep.error(f"{d['req']}: link to {d['kind']} {d['to']} - no such target (from {d['from'] or 'the designer'})")
    reqs = {r["id"]: r for t in tables.values() for r in t["requirements"]}
    pairs = 0
    for rid, r in reqs.items():
        for p in r.get("parent", []):
            pairs += 1
            if p not in reqs:
                rep.error(f"{rid}: parent {p} does not exist")
            elif rid not in reqs[p].get("allocated_to", []):
                rep.error(f"{rid}: parent {p} does not list it in allocated_to")
        for a in r.get("allocated_to", []):
            pairs += 1
            if a not in reqs:
                rep.error(f"{rid}: allocated_to {a} does not exist")
            elif rid not in reqs[a].get("parent", []):
                rep.error(f"{rid}: allocated_to {a}, which does not name it as parent")
    n = sum(len(r["links"]) for r in reqs.values())
    rep.note(f"{n} stored links, {len(res['dangling'])} dangling; {pairs} parent/allocation references")


# ---------------------------------------------------------------- inputs

def check_inputs(rep, tables, ev, res):

    """
    Purpose: Every file the matrix depends on was read and stamped; stale
             inputs and stale quotes are listed (warnings).
    """
    want = [f for f in sorted((E.VA / "requirements").glob("*.json"))]
    want += [E.EVID / "mutation" / f"{m}.json" for m in ev["mutation"]]
    want += list(E.checker_files().values())
    want += [E.TBBUILD / b / "covers.tsv" for b in ev["regression"]
             if (E.TBBUILD / b / "covers.tsv").exists()]
    keys = set(E.INPUTS)
    missing = []
    for p in want:
        try:
            k = str(p.resolve().relative_to(E.REPO))
        except ValueError:
            k = "$TBBUILD/" + str(p.resolve().relative_to(E.TBBUILD.resolve()))
        if k not in keys:
            missing.append(k)
    for k in missing:
        rep.error(f"{k} was not read by the matrix readers")
    for k, v in E.INPUTS.items():
        if not re.fullmatch(r"[0-9a-f]{40}", v.get("sha1", "")):
            rep.error(f"{k} has no hash stamp")
    stale = RS.stale_inputs(tables, ev)
    for s in stale:
        rep.warn(f"stale input - {s['kind']}, {s['unit']}: {s['what']}")
    st = sorted((r, rr["stale"]) for r, rr in res["reqs"].items() if rr["stale"])
    for r, why in st:
        rep.warn(f"stale requirement - {r}: {why}")
    built = E.VA / "build" / "trace_matrix" / "matrix.json"
    if built.exists():
        doc = json.loads(built.read_text())
        changed = sorted(k for k, v in doc.get("inputs", {}).items()
                         if k in E.INPUTS and E.INPUTS[k]["sha1"] != v.get("sha1"))
        gone = sorted(set(doc.get("inputs", {})) - keys)
        if not E.same_commit(doc.get("commit", ""), ev["head"]) or changed or gone:
            rep.warn(f"build/trace_matrix was built at {doc.get('commit')} and {len(changed)} of its inputs have "
                     f"changed since ({len(gone)} no longer read) - make trace_matrix")
    rep.note(f"{len(E.INPUTS)} inputs stamped, {len(missing)} expected inputs unread; {len(stale)} stale inputs, "
             f"{len(st)} stale requirements (flagged, not refused)")


# ---------------------------------------------------------------- kills

MD_ALL = re.compile(r"^\| all \| (\d+) \| (\d+) \|", re.M)


def check_kills(rep, ev, res):

    """
    Purpose: The kills the matrix attributes reconcile with the mutation
             records, module by module.
    """
    ix = res["index"]
    edges_q = sum(len(v) for v in ix["kills_of"].values())
    edges_m = sum(len(v) for v in ix["killers"].values())
    if edges_q != edges_m:
        rep.error(f"kill edges: {edges_q} counted per assertion, {edges_m} per mutant")
    total = {"killed": 0, "attributed": 0, "tests_only": 0, "unresolved": 0}
    for m, rec in sorted(ev["mutation"].items()):
        raw = json.loads((E.EVID / "mutation" / f"{m}.json").read_text())
        c, _ = REC.counts(raw)
        mine = {mid for mid, e in rec["mutants"].items() if e["state"] == "killed"}
        if len(mine) != c["killed"]:
            rep.error(f"{m}: the matrix reads {len(mine)} killed, record.py counts {c['killed']}")
        md = E.EVID / "mutation" / f"{m}.md"
        if md.exists():
            hit = MD_ALL.search(md.read_text())
            if not hit:
                rep.error(f"{m}.md: no 'all' row in its Now table")
            elif int(hit.group(2)) != len(mine):
                rep.error(f"{m}: {m}.md says {hit.group(2)} killed, the matrix reads {len(mine)}")
        attributed = {mid for mid in mine if ix["killers"].get(mid)}
        by_assert = {mid for q, ms in ix["kills_of"].items() for mid in ms if mid in rec["mutants"]}
        if attributed != by_assert:
            rep.error(f"{m}: {len(attributed)} killed mutants have an assertion killer, "
                      f"{len(by_assert)} appear under some assertion's kills")
        tests_only = {mid for mid in mine if not rec["mutants"][mid]["killers"]}
        unresolved = mine - attributed - tests_only
        if len(attributed) + len(tests_only) + len(unresolved) != len(mine):
            rep.error(f"{m}: killed mutants do not split into attributed / tests only / unresolved")
        not_killed = [mid for mid in by_assert if rec["mutants"][mid]["state"] != "killed"]
        for mid in not_killed:
            rep.error(f"{mid}: credited as a kill but its state is {rec['mutants'][mid]['state']}")
        for k, v in (("killed", mine), ("attributed", attributed), ("tests_only", tests_only),
                     ("unresolved", unresolved)):
            total[k] += len(v)
        if unresolved:
            rep.warn(f"{m}: {len(unresolved)} killed mutants name only labels no checker has now (gap 9)")
    for rid, rr in res["reqs"].items():
        for lv in RS.LEVELS:
            bad = [mid for mid in rr["levels"][lv]["kills"] if res["mutants"][mid][1]["state"] != "killed"]
            if bad:
                rep.error(f"{rid}: kills {', '.join(bad)} that are not killed")
    rep.note(f"{total['killed']} killed mutants in {len(ev['mutation'])} records = {total['attributed']} attributed "
             f"to assertions + {total['tests_only']} killed by tests or checks alone + {total['unresolved']} named "
             f"only by labels no checker has; {edges_q} assertion-kill edges")


# ---------------------------------------------------------------- labels

def fresh_labels(path):

    """
    Purpose: The assertion and cover labels of one checker, read with the
             shared SystemVerilog tokeniser (svparse) - a different path
             from the matrix's regular expression: <id> : assert|cover
             property, outside comments and strings.
    """
    code, _ = svparse.blank(pathlib.Path(path).read_text())
    toks = svparse.tokenize(code)
    out = {"assert": set(), "cover": set()}
    for i in range(len(toks) - 3):
        if toks[i].kind == "id" and toks[i + 1].text == ":" and toks[i + 2].text in ("assert", "cover") \
                and toks[i + 3].text == "property":
            out[toks[i + 2].text].add(toks[i].text)
    return out


def check_labels(rep, res):

    """Purpose: The matrix's labels equal a fresh parse of sva/, and follow the a_ / c_ naming."""
    nodes = res["index"]["nodes"]
    na = nc = 0
    for m, p in sorted(E.checker_files().items()):
        got = fresh_labels(p)
        mine = {k: {n["label"] for n in nodes.values() if n["module"] == m and n["kind"] == kind}
                for k, kind in (("assert", "assertion"), ("cover", "cover"))}
        for k in ("assert", "cover"):
            for lb in sorted(got[k] - mine[k]):
                rep.error(f"{p.name}: {k} {lb} is in the checker, not in the matrix")
            for lb in sorted(mine[k] - got[k]):
                rep.error(f"{p.name}: {k} {lb} is in the matrix, not in the checker")
        for lb in sorted(got["assert"]):
            if not lb.startswith("a_"):
                rep.warn(f"{p.name}: assertion {lb} does not start a_")
        for lb in sorted(got["cover"]):
            if not lb.startswith("c_"):
                rep.warn(f"{p.name}: cover {lb} does not start c_")
        na += sum(1 for lb in got["assert"] if lb.startswith("a_"))
        nc += sum(1 for lb in got["cover"] if lb.startswith("c_"))
    ma = sum(1 for n in nodes.values() if n["kind"] == "assertion")
    mc = sum(1 for n in nodes.values() if n["kind"] == "cover")
    if (na, nc) != (ma, mc):
        rep.error(f"fresh parse {na} a_ / {nc} c_, the matrix {ma} / {mc}")
    rep.note(f"fresh parse of {len(E.checker_files())} checkers: {na} a_ / {nc} c_ labels; the matrix: {ma} / {mc}")


# ---------------------------------------------------------------- determinism

def check_determinism(rep):

    """Purpose: Two builds of the matrix, in separate processes with different hash seeds, give byte-identical files."""
    with tempfile.TemporaryDirectory() as tmp:
        outs = []
        for k, seed in (("a", "1"), ("b", "2")):
            # PYTHONHASHSEED: a different hash seed per build, so an output
            #                 that depends on set or dict order differs
            d = pathlib.Path(tmp) / k
            r = subprocess.run([sys.executable, str(HERE / "trace_matrix.py"), "--out", str(d)],
                               capture_output=True, text=True, env={**os.environ, "PYTHONHASHSEED": seed})
            if r.returncode != 0:
                rep.error(f"trace_matrix.py failed: {r.stderr.strip()[-400:]}")
                return
            outs.append(d)
        names = sorted(p.name for p in outs[0].iterdir())
        other = sorted(p.name for p in outs[1].iterdir())
        if names != other:
            rep.error(f"the two builds wrote different files: {sorted(set(names) ^ set(other))}")
        _match, diff, errs = filecmp.cmpfiles(outs[0], outs[1], names, shallow=False)
        for f in diff + errs:
            rep.error(f"{f} differs between two builds")
        rep.note(f"two builds, {len(names)} files each, {len(names) - len(diff) - len(errs)} byte-identical")


# ---------------------------------------------------------------- fixtures

def fixture_evidence():

    """
    Purpose: The fake module's evidence, read the way the matrix reads the
             real one: its contract with the contract extractor, its checker
             with the matrix's checker reader; the rest (mutation, cover
             hits, a test, a gap-closure run) from fixtures/fx_evidence.json
             in the readers' output form.
    """
    saved = dict(E.INPUTS)
    rtl = FIXTURES / "fx_counter.sv"
    src = svparse.parse(str(rtl))
    rel = str(rtl.relative_to(E.REPO))
    contract = XC.contract(src, src.units[0], rel)
    ck = E.checker(FIXTURES / "fx_counter_sva.sv")
    E.INPUTS.clear()
    E.INPUTS.update(saved)
    fx = json.loads((FIXTURES / "fx_evidence.json").read_text())
    for b in fx["regression"].values():
        b["covers"] = {(f, lb): n for f, lb, n in b["covers"]}
    table = json.loads((FIXTURES / "fx_counter.json").read_text())
    ev = {"head": "fixture", "contracts": {"fx_counter": contract}, "extraction": {}, "shadow": [], "expand": [],
          "checkers": {"fx_counter": ck}, "letters": {}, "mutation": fx["mutation"], "regression": fx["regression"],
          "tests": fx["tests"], "bins": {}, "close_gaps": fx["close_gaps"], "mine": [], "lint": {}, "crs": [],
          "readme": [], "readme_text": ""}
    return {"fx_counter": table}, ev


def fixture_gaps(tables, ev):

    """Purpose: The resolved fixture and its gap sections."""
    res = RS.resolve(tables, ev)
    return res, TM.gaps(tables, ev, res, [], RS.uncovered_contract(tables, ev))


def check_fixtures(rep):

    """
    Purpose: The fake module's gaps are the ones known in advance, each
             perturbation of the clean requirement moves it into its gap,
             and bad tables are refused.
    """
    tables, ev = fixture_evidence()
    R = lambda n: f"fx_counter.R{n:03d}"  # noqa: E731
    Q = lambda lb: f"fx_counter_sva:{lb}"  # noqa: E731

    def expect(what, got, want):
        if sorted(got) != sorted(want):
            rep.error(f"fixture: {what}: got {sorted(got)}, expected {sorted(want)}")
        else:
            rep.note(f"fixture: {what}: {sorted(got) or 'none'}")

    res, g = fixture_gaps(tables, ev)
    nodes = res["index"]["nodes"]
    expect("labels read (a_)", [n["label"] for n in nodes.values() if n["kind"] == "assertion"],
           ["a_count_wraps", "a_hold_when_disabled", "a_load_takes_value", "a_count_known"])
    expect("labels read (c_)", [n["label"] for n in nodes.values() if n["kind"] == "cover"],
           ["c_count_wrapped", "c_held", "c_loaded"])
    expect("fresh parse equals the reader",
           sorted(fresh_labels(FIXTURES / "fx_counter_sva.sv")["assert"]
                  | fresh_labels(FIXTURES / "fx_counter_sva.sv")["cover"]),
           sorted(n["label"] for n in nodes.values()))
    expect("gap 1 no assertion/cover/test, headline", g[1]["confirmed"], [R(4), R(6)])
    expect("gap 1 no assertion/cover/test, with imported", g[1]["any"], [R(4)])
    expect("gap 2 only imported links", g[2], [R(6)])
    expect("gap 3 assertions with no cover", g[3]["no_cover"], [Q("a_count_known")])
    expect("gap 3 assertions whose covers never hit", g[3]["covers_unhit"], [Q("a_load_takes_value")])
    expect("gap 3 covers at zero", g[3]["zero"], [Q("c_loaded")])
    expect("gap 4 killed no mutant, headline", g[4]["confirmed"], [R(2), R(5)])
    expect("gap 4 killed no mutant, with imported", g[4]["any"], [R(2), R(5)])
    expect("gap 5 untested, headline", g[5]["confirmed"], [R(3), R(4), R(6)])
    expect("gap 5 untested, with imported", g[5]["any"], [R(3), R(4)])
    expect("gap 6 orphan assertions, headline", g[6]["confirmed"]["asserts"], [Q("a_count_known")])
    expect("gap 6 orphan assertions, with imported", g[6]["any"]["asserts"], [Q("a_count_known")])
    expect("gap 6 orphan covers", g[6]["any"]["covers"], [])
    expect("gap 7 live survivors", g["live"], ["fx_counter.48.AIM.1"])
    expect("gap 7 unmapped survivors", g[7]["any"], ["fx_counter.48.AIM.1"])
    expect("gap 8 stale quotes", [r for r, _ in g[8]["stale_reqs"]], [R(5)])
    clean = res["reqs"][R(1)]["levels"]["confirmed"]
    expect("clean requirement kills", clean["kills"], ["fx_counter.40.ROR.1"])
    expect("clean requirement tests", clean["tests"], ["tb:fx_counter_tb"])
    expect("unique kills of the clean requirement", clean["unique_kills"], ["fx_counter.40.ROR.1"])
    expect("load requirement kills (shared with the orphan)", res["reqs"][R(3)]["levels"]["any"]["kills"],
           ["fx_counter.44.SDL.1"])

    def in_gaps(t, e, rid):
        _r, gg = fixture_gaps(t, e)
        out = []
        for k in (1, 4, 5):
            if rid in gg[k]["confirmed"]:
                out.append(k)
        if rid in gg[2]:
            out.append(2)
        if rid in [r for r, _ in gg[8]["stale_reqs"]]:
            out.append(8)
        return sorted(out)

    expect("the clean requirement's gaps", in_gaps(tables, ev, R(1)), [])
    t = copy.deepcopy(tables)
    t["fx_counter"]["requirements"][0]["links"] = []
    expect("perturbed: link deleted", in_gaps(t, ev, R(1)), [1, 5])
    e = copy.deepcopy(ev)
    e["regression"]["sv/fx_counter_tb"]["covers"][("fx_counter_sva.sv", "c_count_wrapped")] = 0
    _r, gg = fixture_gaps(tables, e)
    expect("perturbed: cover zeroed - gap 3", [q for q in gg[3]["covers_unhit"] if q == Q("a_count_wraps")],
           [Q("a_count_wraps")])
    expect("perturbed: cover zeroed - gaps", in_gaps(tables, e, R(1)), [5])
    e = copy.deepcopy(ev)
    e["mutation"]["fx_counter"]["mutants"]["fx_counter.40.ROR.1"]["killers"] = []
    expect("perturbed: kill dropped", in_gaps(tables, e, R(1)), [4])
    t = copy.deepcopy(tables)
    r1 = t["fx_counter"]["requirements"][0]
    r1["text"] = "The counter wraps from its top value to one."
    r1["fingerprint"] = S.fingerprint(r1["text"])
    expect("perturbed: quote edited", in_gaps(t, ev, R(1)), [8])
    t = copy.deepcopy(tables)
    t["fx_counter"]["requirements"][0]["links"][0].update(how="imported", confirmed=False, **{"from": "fixture"})
    expect("perturbed: link unconfirmed", in_gaps(t, ev, R(1)), [1, 2, 5])
    t = copy.deepcopy(tables)
    t["fx_counter"]["requirements"][0]["links"][0]["to"] = Q("a_no_such_label")
    res2 = RS.resolve(t, ev)
    expect("perturbed: link to a missing label is dangling", [d["to"] for d in res2["dangling"]],
           [Q("a_no_such_label")])
    # bad tables: refused by the schema and the id-reuse checks
    good = tables["fx_counter"]
    expect("the fixture table is well formed", S.validate(good), [])
    bad = copy.deepcopy(good)
    bad["requirements"][1]["id"] = R(1)
    expect("a repeated id is refused", [p for p in S.validate(bad) if "used twice" in p],
           [f"table: {R(1)}: id used twice"])
    bad = copy.deepcopy(good)
    bad["requirements"][0]["id"] = R(8)
    expect("an id at next_id is refused", [p for p in S.validate(bad) if "next_id" in p],
           [f"table: {R(8)}: number not below next_id[R] = 8"])
    bad = copy.deepcopy(good)
    bad["requirements"][0]["text"] += " Changed."
    expect("a fingerprint that does not match is refused", [p for p in S.validate(bad) if "fingerprint" in p],
           [f"table: {R(1)}: fingerprint does not match the text"])
    newer = copy.deepcopy(good)
    del newer["requirements"][3]
    expect("a deleted id is refused", id_reuse(good, newer, "fx"),
           [f"fx: {R(4)} was in the table and is gone - retire it (status retired), never delete"])
    newer = copy.deepcopy(good)
    newer["requirements"][0]["text"] = "Another quote."
    newer["requirements"][0]["fingerprint"] = S.fingerprint("Another quote.")
    expect("a reused id is refused", id_reuse(good, newer, "fx"),
           [f"fx: {R(1)} now names another quote - give the new quote a new id, retire the old"])
    newer = copy.deepcopy(good)
    newer["next_id"]["R"] = 5
    expect("a next_id that went down is refused", [p for p in id_reuse(good, newer, "fx") if "next_id" in p],
           ["fx: next_id[R] went down from 8 to 5"])
    newer = copy.deepcopy(good)
    newer["requirements"][3]["status"] = "retired"
    newer["requirements"][3]["retired_why"] = "fixture"
    expect("a retired id is accepted", id_reuse(good, newer, "fx") + S.validate(newer), [])


# ---------------------------------------------------------------- main

def main():

    """Purpose: Run every check, print each one's result, exit 1 on any error."""
    ap = argparse.ArgumentParser(description="Self-check of the traceability matrix.")
    ap.add_argument("--strict", action="store_true", help="warnings (stale inputs, stale quotes) are errors too")
    ap.add_argument("--no-determinism", action="store_true", help="skip the two-build comparison (about 25 s)")
    ap.add_argument("-v", "--verbose", action="store_true", help="print every note and warning")
    args = ap.parse_args()
    tables, problems = RS.load_tables()
    ev = RS.load_evidence()
    res = RS.resolve(tables, ev)
    reports = []

    def run(name, fn, *a):
        rep = Report(name)
        try:
            fn(rep, *a)
        except Exception as exc:  # a crash in a check is a failed check
            rep.error(f"check crashed: {type(exc).__name__}: {exc}")
        reports.append(rep)

    run("schema", check_schema, tables, problems)
    run("ids", check_ids, tables)
    run("links", check_links, tables, res)
    run("inputs", check_inputs, tables, ev, res)
    run("kills", check_kills, ev, res)
    run("labels", check_labels, res)
    if not args.no_determinism:
        run("determinism", check_determinism)
    run("fixtures", check_fixtures)
    errors = warnings = 0
    for rep in reports:
        fail = rep.errors or (args.strict and rep.warnings)
        state = "FAIL" if fail else "ok"
        print(f"{state:4s} {rep.name:12s} {len(rep.errors)} errors, {len(rep.warnings)} warnings")
        notes = rep.notes if args.verbose or rep.name != "fixtures" else \
            [f"{len(rep.notes)} expectations met"] if not rep.errors else []
        for n in notes:
            print(f"       {n}")
        for x in rep.errors:
            print(f"       ERROR {x}")
        shown = rep.warnings if args.verbose or args.strict else rep.warnings[:5]
        for x in shown:
            print(f"       warning: {x}")
        if len(shown) < len(rep.warnings):
            print(f"       ... {len(rep.warnings) - len(shown)} more warnings (-v, or gaps.md section 8)")
        errors += len(rep.errors)
        warnings += len(rep.warnings)
    bad = errors + (warnings if args.strict else 0)
    print(f"trace_check at {ev['head']}: {errors} errors, {warnings} warnings"
          + (" (strict: warnings fail)" if args.strict else "") + (" - FAIL" if bad else " - pass"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
