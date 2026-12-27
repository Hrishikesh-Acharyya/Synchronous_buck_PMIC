#!/usr/bin/env python3
#
# Filename:         resolve.py
#
# File Description: The link resolver of the traceability matrix: reads the
#                   requirement tables and the evidence (evidence.py), and
#                   works out for each requirement, at two levels of trust,
#                   what verifies it -
#                     confirmed  only the links the designer has confirmed;
#                                the headline numbers are these
#                     any        confirmed and imported links together;
#                                shown beside the headline, marked
#                                unconfirmed
#                   and for each piece of evidence, which requirements it
#                   traces to.
#
#                   From a requirement's linked assertions and covers:
#                     covers     the linked covers and every cover of a
#                                linked assertion's PAC group (its paired
#                                covers), with their hits in every
#                                regression build
#                     tests      the testbenches whose run hit one of those
#                                covers (a cocotb suite as a whole: its
#                                regression is one run), and the cocotb tests
#                                that failed on a mutant one of its
#                                assertions also caught (kill attribution)
#                     kills      the mutants its assertions caught, from the
#                                mutation records' killed_by lists (every
#                                assertion that failed, not the first only);
#                                unique kills are the ones no other
#                                requirement's assertions caught
#                     survivors  the live survivors (not decided equivalent
#                                or accepted) of a gap-closure group whose
#                                closing checks include one of its
#                                assertions
#                     score      kills / (kills + mapped survivors) - a
#                                kill-attributed score, not an
#                                independently sampled fault set
#                   A label is qualified by its checker (<module>_sva:<label>),
#                   since some labels repeat across checkers. A mutation
#                   record names bare labels: one is read as the mutated
#                   module's own checker's when it has it, else as the one
#                   checker that has it, else as every checker that has it
#                   (counted as ambiguous).
#
#                   Also: stale requirements (quote no longer at its source),
#                   stale and missing inputs, contract text no requirement
#                   quotes, dangling links and undefined ids, and inferred
#                   link suggestions (token overlap - never counted).
#
#                   Usage: imported by trace_matrix.py.
#
# Global variables: LEVELS, LIVE_DECISIONS - see below

import json
import re
import statistics
import sys
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence as E  # noqa: E402
import schema as S  # noqa: E402

# LEVELS: the trust levels, headline first
LEVELS = ("confirmed", "any")
# LIVE_DECISIONS: a survivor with one of these decisions (or none) is live -
#                 not decided equivalent: an undecided survivor, a gap still
#                 to close, or a real difference accepted on purpose. All of
#                 them count against a mutation score
LIVE_DECISIONS = (None, "gap", "accepted")
# CHECK_LABEL: an assertion or cover label inside a gap-closure check entry,
#              which may carry words around it ("a_x (existing)")
CHECK_LABEL = re.compile(r"\b[ac]_\w+")
# TARGET_SUITE: the mutation target a cocotb test name is read against
TARGET_SUITE = {"tb_host_if": "host_if", "tb_top_cocotb": "pmic_top_cocotb"}
# STOP: words left out of the token overlap of the suggestions
STOP = set("""a an the and or of to in on at by for from with is are be been it its this that these those as
not no so than then once when while every each any all one two only also same next first last into out
over under after before must may can does do which what where who whose whether there their they
""".split())


def load_tables():

    """
    Purpose: Every requirement table in requirements/, by module ("SYS" for
             system.json), with the problems of its form (schema.validate).
    """
    tables, problems = {}, []
    for f in sorted((E.VA / "requirements").glob("*.json")):
        t = E.read_json(f)
        problems += S.validate(t, f"requirements/{f.name}")
        tables[t.get("module", f.stem)] = t
    return tables, problems


def load_evidence():

    """Purpose: Every reader's output, read once."""
    rd, readme_text = E.readme()
    ev = {"head": E.head(), "contracts": E.contracts(), "extraction": E.contract_extraction(),
          "shadow": E.shadow_runs(), "expand": E.expand_runs(), "checkers": E.checkers(),
          "letters": E.letter_ids(), "mutation": E.mutation(), "regression": E.regression(),
          "tests": E.tests(), "bins": E.fcov_bins(), "close_gaps": E.close_gaps_runs(),
          "mine": E.mine_runs(), "lint": E.lint(), "crs": E.change_requests(), "readme": rd,
          "readme_text": readme_text}
    return ev


def build_index(ev):

    """
    Purpose: The evidence nodes: every assertion and cover by qualified
             label with its checker, group and section; the cover hits per
             regression build; each bare label's checkers; each mutant's
             qualified killers; and the test ids.
    """
    nodes, bare = {}, {}
    for m, ck in ev["checkers"].items():
        sva = f"{m}_sva"
        group_of = {}
        for g in ck["groups"]:
            for lb in g["asserts"] + g["covers"]:
                group_of[lb] = g
        for kind in ("asserts", "covers"):
            for lb, line in ck[kind].items():
                q = f"{sva}:{lb}"
                g = group_of.get(lb)
                nodes[q] = {"id": q, "kind": "assertion" if kind == "asserts" else "cover", "module": m,
                            "file": ck["file"], "line": line, "label": lb,
                            "group": g["name"] if g else None, "section": g["section"] if g else "ungrouped",
                            "tag": g["tag"] if g else "", "purpose": g["purpose"] if g else "",
                            "group_covers": [f"{sva}:{c}" for c in g["covers"]] if g else [],
                            "group_asserts": [f"{sva}:{a}" for a in g["asserts"]] if g else []}
                bare.setdefault(lb, []).append(q)
    # cover hits: {qualified cover: {build: hits}}
    hits = {}
    file_module = {pathlib.Path(ck["file"]).name: m for m, ck in ev["checkers"].items()}
    for b, r in ev["regression"].items():
        for (f, lb), n in r["covers"].items():
            m = file_module.get(f)
            if m:
                hits.setdefault(f"{m}_sva:{lb}", {})[b] = hits.get(f"{m}_sva:{lb}", {}).get(b, 0) + n
    # killers: mutant -> qualified labels; ambiguous resolutions counted
    killers, ambiguous = {}, 0
    tests_by_name = {}
    for tid, t in ev["tests"].items():
        if t["kind"] == "cocotb":
            tests_by_name.setdefault(tid.split(":", 1)[1], []).append(tid)
    mutant_tests = {}
    for m, rec in ev["mutation"].items():
        for mid, e in rec["mutants"].items():
            qs = set()
            for lb in e["killers"]:
                own = f"{m}_sva:{lb}"
                cands = [own] if own in nodes else bare.get(lb, [])
                if len(cands) > 1:
                    ambiguous += 1
                qs |= set(cands)
            killers[mid] = qs
            ts = set()
            suites = {TARGET_SUITE.get(t.split(",")[0]) for t in e["targets"]} - {None}
            for name in e["tests"]:
                cands = [t for t in tests_by_name.get(name, []) if not suites or t.split(":")[0] in suites]
                ts |= set(cands or tests_by_name.get(name, []))
            mutant_tests[mid] = ts
    kills_of = {}
    for mid, qs in killers.items():
        for q in qs:
            kills_of.setdefault(q, set()).add(mid)
    # gap-closure groups: live survivors -> qualified closing checks
    closing, cited = {}, []
    for run in ev["close_gaps"]:
        for g in run["groups"]:
            qs = set()
            for entry in g["checks"]:
                for lb in check_labels(entry, tests_by_name):
                    own = f"{run['unit']}_sva:{lb}"
                    if own in nodes or lb in bare:
                        qs |= {own} if own in nodes else set(bare[lb])
                    else:
                        cited.append((run["folder"], f"gap group {g['group']}", lb))
            for mid in g["mutants"]:
                closing.setdefault(mid, set()).update(qs)
    for m, rec in ev["mutation"].items():
        for mid, e in rec["mutants"].items():
            for lb in e["killers"]:
                if lb not in bare:
                    cited.append((f"evidence/mutation/{m}.json", mid, lb))
    for run in ev["mine"]:
        for it in run["items"]:
            if it["id"] in run["kept"] and it["name"] and f"a_{it['name']}" not in bare:
                cited.append((run["folder"], f"kept {it['id']}", f"a_{it['name']}"))
    return {"nodes": nodes, "bare": bare, "hits": hits, "killers": killers, "kills_of": kills_of,
            "ambiguous": ambiguous, "mutant_tests": mutant_tests, "closing": closing,
            "build_test": build_tests(ev), "cited": sorted(set(cited))}


def check_labels(entry, tests_by_name):

    """
    Purpose: The assertion and cover labels a gap-closure check entry names.
             An entry is a label, a label with words around it, a cocotb
             test's name (no label - the test is the check), or a sentence
             with no label in it.
    """
    if entry.strip() in tests_by_name:
        return []
    return CHECK_LABEL.findall(entry)


def build_tests(ev):

    """
    Purpose: The test id a regression build speaks for: a unit or
             integration testbench by its tb:<top>, a cocotb suite by its
             suite id.
    """
    out = {}
    for tid, t in ev["tests"].items():
        if t["kind"] != "cocotb":
            out[t["build"]] = tid
    for suite, (_t, _c, _x, build) in E.SUITES.items():
        out[build] = f"suite:{suite}"
    return out


def mutant_index(ev):

    """Purpose: {mutant id: (module, entry)} over every record."""
    return {mid: (m, e) for m, rec in ev["mutation"].items() for mid, e in rec["mutants"].items()}


def stale_reason(req, module, ev):

    """
    Purpose: Why a requirement's quote is no longer at its source, or "" when
             it is. A contract quote is looked for in the contract at HEAD;
             a README quote in the README section; a derived requirement's
             in its mine_traces record.
    """
    src, text = req["source"], req["text"]
    if src.startswith("readme:"):
        return "" if S.normalise(text) in S.normalise(ev["readme_text"]) else "quote no longer in the README"
    if src.startswith("mined:"):
        _, run, cid = src.split(":", 2)
        r = next((r for r in ev["mine"] if r["folder"] == run), None)
        it = next((i for i in (r or {}).get("items", []) if i["id"] == cid), None)
        if not it:
            return f"no candidate {cid} in {run}"
        return "" if S.normalise(it["purpose"] or it["rule"]) == S.normalise(text) else "quote differs from the record"
    rec = ev["contracts"].get("reg_file" if src.startswith("regmap:") and module == "SYS" else module)
    if rec is None:
        return f"no contract for {module} at HEAD"
    if E.contract_text(rec, src) is None:
        return f"{src} is no longer in the contract"
    return "" if E.quote_present(rec, src, text) else f"quote no longer in {src} at HEAD"


def resolve(tables, ev):

    """
    Purpose: The resolved matrix: per requirement, per trust level, its
             assertions, covers, hits, tests, kills, survivors and score;
             per evidence node, the requirements it traces to. Also the
             dangling links found on the way.
    """
    ix = build_index(ev)
    nodes, hits = ix["nodes"], ix["hits"]
    mutants = mutant_index(ev)
    runs = {r["folder"] for r in ev["shadow"]}
    tests = ev["tests"]
    bins = {b for s in ev["bins"].values() for b in s["bins"]}
    reqs, dangling = {}, []
    for module, t in sorted(tables.items()):
        for r in t["requirements"]:
            rr = {"id": r["id"], "module": module, "req": r, "stale": stale_reason(r, module, ev), "levels": {}}
            for level in LEVELS:
                use = [ln for ln in r["links"] if level == "any" or ln.get("confirmed")]
                asserts, covers, shadow, tlinks, blinks, slinks = set(), set(), [], set(), set(), []
                for ln in use:
                    to, kind = ln["to"], ln["kind"]
                    ok = True
                    if kind in ("assertion", "cover"):
                        n = nodes.get(to)
                        ok = n is not None and n["kind"] == kind
                        if ok:
                            (asserts if kind == "assertion" else covers).add(to)
                    elif kind == "shadow":
                        ok = to in runs
                        if ok:
                            shadow.append(to)
                    elif kind == "test":
                        ok = to in tests or to.startswith("suite:") and to[6:] in E.SUITES
                        if ok:
                            tlinks.add(to)
                    elif kind == "bin":
                        ok = to in bins
                        if ok:
                            blinks.add(to)
                    elif kind == "static":
                        slinks.append(to)
                    if not ok and level == "any":
                        dangling.append({"req": r["id"], "to": to, "kind": kind, "from": ln.get("from", "")})
                paired = set(covers)
                for a in asserts:
                    paired |= set(nodes[a]["group_covers"])
                cover_hits = {c: sum(hits.get(c, {}).values()) for c in sorted(paired)}
                exercised_by = set(tlinks)
                for c in paired:
                    for b, n in hits.get(c, {}).items():
                        if n > 0:
                            exercised_by.add(ix["build_test"].get(b, b))
                kills = set()
                for a in asserts:
                    kills |= ix["kills_of"].get(a, set())
                kill_tests = set()
                for mid in kills:
                    kill_tests |= ix["mutant_tests"].get(mid, set())
                survivors = sorted(mid for mid, qs in ix["closing"].items() if qs & asserts and mid in mutants
                                   and mutants[mid][1]["state"] == "survived"
                                   and mutants[mid][1]["decision"] in LIVE_DECISIONS)
                rr["levels"][level] = {
                    "asserts": sorted(asserts), "covers": sorted(paired), "cover_hits": cover_hits,
                    "exercised": any(v > 0 for v in cover_hits.values()), "tests": sorted(exercised_by),
                    "kill_tests": sorted(kill_tests), "kills": sorted(kills), "survivors": survivors,
                    "shadow": sorted(shadow), "bins": sorted(blinks), "static": sorted(slinks),
                    "links": len(use)}
            reqs[r["id"]] = rr
    # unique kills: mutants no other requirement's assertions caught
    for level in LEVELS:
        owners = {}
        for rid, rr in reqs.items():
            for mid in rr["levels"][level]["kills"]:
                owners.setdefault(mid, set()).add(rid)
        for rid, rr in reqs.items():
            lv = rr["levels"][level]
            lv["unique_kills"] = sorted(m for m in lv["kills"] if owners[m] == {rid})
            k, s = len(lv["kills"]), len(lv["survivors"])
            lv["score"] = round(100.0 * k / (k + s), 1) if k + s else None
    # backward: evidence node -> requirements, per level
    back = {level: {} for level in LEVELS}
    for rid, rr in reqs.items():
        for level in LEVELS:
            lv = rr["levels"][level]
            for q in lv["asserts"] + lv["covers"] + lv["tests"] + lv["kill_tests"] + lv["bins"] + lv["shadow"]:
                back[level].setdefault(q, set()).add(rid)
    return {"reqs": reqs, "back": back, "index": ix, "dangling": dangling, "mutants": mutants}


def stale_inputs(tables, ev):

    """
    Purpose: Every input older than what it describes, or missing:
             build/contract/ not extracted at HEAD for a unit whose RTL has
             changed since; a shadow-model, expand_checkers or mutation run
             on a module whose RTL (or checker) has changed since; a cover
             file older than the newest commit of a checker it reports on,
             or of that checker's RTL; a module whose testbench has no
             regression build or no cover file; a requirement table seeded
             from a contract that has changed since.
             A module's checker is short of cover data only when no build
             reports its covers: the integration testbench binds no checker,
             so pmic_top's covers come from the cocotb suite's build, and a
             testbench build with no cover file is not flagged when another
             build reports that checker.
    """
    out = []
    head = ev["head"]
    for unit, rec in sorted(ev["contracts"].items()):
        got = ev["extraction"].get(unit, "")
        if got and not E.same_commit(got, head) and E.changed_since(got, rec["file"]):
            out.append({"kind": "contract", "unit": unit,
                        "what": f"build/contract/{unit}.json extracted at {got}; {rec['file']} has changed since "
                                f"(last change {rec['last_change']}) - make contract"})
        elif not got:
            out.append({"kind": "contract", "unit": unit, "what": f"no build/contract/{unit}.json"})
        if rec.get("dirty"):
            out.append({"kind": "contract", "unit": unit, "what": f"{rec['file']} has uncommitted changes"})
    for name, runs, paths in (("shadow model", ev["shadow"], lambda m: [ev["contracts"][m]["file"]]),
                              ("expand_checkers", ev["expand"],
                               lambda m: [ev["contracts"][m]["file"], ev["checkers"][m]["file"]])):
        for m, run in sorted(E.latest_per_unit(runs).items()):
            if m not in ev["contracts"]:
                continue
            changed = [p for p in paths(m) if E.changed_since(run["contract_commit"], p)]
            if changed:
                out.append({"kind": name, "unit": m,
                            "what": f"{run['folder']} (contract at {run['contract_commit']}): "
                                    + ", ".join(changed) + " changed since"})
    for m, rec in sorted(ev["mutation"].items()):
        lr = rec.get("last_run", {})
        if m not in ev["contracts"] or m not in ev["checkers"]:
            continue
        changed = [p for p in (ev["contracts"][m]["file"], ev["checkers"][m]["file"])
                   if E.changed_since(lr.get("commit", ""), p)]
        if changed:
            out.append({"kind": "mutation", "unit": m,
                        "what": f"newest mutation run at {lr.get('commit')} ({lr.get('date')}): "
                                + ", ".join(changed) + " changed since"})
    file_module = {pathlib.Path(ck["file"]).name: m for m, ck in ev["checkers"].items()}
    for b, r in sorted(ev["regression"].items()):
        if r["covers_mtime"] is None:
            continue
        reported = sorted({file_module[f] for (f, _l) in r["covers"] if f in file_module})
        late = []
        for m in reported:
            for p in (ev["checkers"][m]["file"], ev["contracts"].get(m, {}).get("file")):
                if p:
                    c, t = E.last_change(p)
                    if t > r["covers_mtime"]:
                        late.append(f"{p} ({c})")
        if late:
            out.append({"kind": "regression", "unit": b,
                        "what": f"$TBBUILD/{b}/covers.tsv is older than " + ", ".join(sorted(set(late)))})
    # A module's covers may come from a build other than its mutation
    # testbench's: the integration testbench binds no checker, so pmic_top's
    # covers are reported by the cocotb suite. A module is short of cover
    # data only when no build reports its checker's covers.
    reporting = {}
    for b, r in ev["regression"].items():
        for (f, _l) in r["covers"]:
            if f in file_module:
                reporting.setdefault(file_module[f], set()).add(b)
    for m in sorted(ev["checkers"]):
        _, b = E.testbench_of(m)
        r = ev["regression"].get(b)
        if r is None:
            out.append({"kind": "regression", "unit": m, "what": f"no regression build $TBBUILD/{b} - run its testbench"})
        if not reporting.get(m):
            out.append({"kind": "regression", "unit": m,
                        "what": f"no regression build under $TBBUILD reports the covers of {ev['checkers'][m]['file']}"
                                + (f" ($TBBUILD/{b} has no covers.tsv)" if r is not None and r["covers_mtime"] is None
                                   else "")})
    for m, t in sorted(tables.items()):
        if m in ev["contracts"] and E.changed_since(t.get("contract_commit", ""), ev["contracts"][m]["file"]):
            out.append({"kind": "requirements", "unit": m,
                        "what": f"requirements/{m}.json was seeded at {t.get('contract_commit')}; "
                                f"{ev['contracts'][m]['file']} has changed since"})
    return out


def uncovered_contract(tables, ev):

    """
    Purpose: The contract text at HEAD that no requirement of the module
             quotes: per module, the stretches of its description left when
             every quote is taken out (ignoring short fragments and the
             register-map scaffolding), and the ports and parameters with a
             description no requirement quotes. New contract text that the
             clause tables predate shows here.
    """
    out = {}
    for m, rec in sorted(ev["contracts"].items()):
        t = tables.get(m)
        if not t or rec.get("kind") == "package":
            continue
        quotes = [r for r in t["requirements"] if r.get("status") != "retired"]
        desc = S.normalise(rec.get("description", ""))
        for r in quotes:
            if r["source"] == "description" or r["source"].startswith("regmap:"):
                desc = desc.replace(S.normalise(r["text"]), "\0")
        left = [s.strip(" .,;:-") for s in desc.split("\0")]
        left = [s for s in left if len(re.findall(r"[A-Za-z]{3,}", s)) >= 4]
        fields = []
        for kind, items in (("port", rec.get("ports", [])), ("param", rec.get("parameters", []))):
            for it in items:
                if not it.get("description"):
                    continue
                src = f"{kind}:{it['name']}"
                d = S.normalise(it["description"])
                for r in quotes:
                    if r["source"] == src:
                        d = d.replace(S.normalise(r["text"]), " ")
                if len(re.findall(r"[A-Za-z]{3,}", d)) >= 4:
                    fields.append({"source": src, "text": S.normalise(d)})
        if left or fields:
            out[m] = {"description": left, "fields": fields}
    return out


def words(text):

    """Purpose: The content words and identifiers of a text, for the token overlap."""
    return {w.lower() for w in re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", text or "") if w.lower() not in STOP}


def suggestions(tables, ev, res, top=3, threshold=0.12):

    """
    Purpose: Inferred links - suggestions only, never stored and never
             counted. For every PAC group none of whose assertions or covers
             traces to a requirement (any level), the requirements of the
             same module whose quote shares the most words with the group's
             Purpose text (Jaccard >= threshold, at most top of them).
    """
    out = []
    back = res["back"]["any"]
    for m, ck in sorted(ev["checkers"].items()):
        t = tables.get(m)
        if not t:
            continue
        cands = [(r["id"], words(r["text"])) for r in t["requirements"] if r.get("status") == "active"
                 and r["verify_by"] != "none"]
        for g in ck["groups"]:
            labels = [f"{m}_sva:{lb}" for lb in g["asserts"] + g["covers"]]
            if any(q in back for q in labels):
                continue
            gw = words(g["purpose"])
            scored = []
            for rid, rw in cands:
                if gw and rw:
                    j = len(gw & rw) / len(gw | rw)
                    if j >= threshold:
                        scored.append((round(j, 2), rid))
            scored.sort(key=lambda x: (-x[0], x[1]))
            out.append({"module": m, "group": g["name"], "section": g["section"], "line": g["line"],
                        "labels": labels, "suggest": scored[:top]})
    return out


def summarise(rr, level):

    """Purpose: The few numbers of one requirement at one level, for the tables."""
    lv = rr["levels"][level]
    return {"asserts": len(lv["asserts"]), "covers": len(lv["covers"]),
            "covers_hit": sum(1 for v in lv["cover_hits"].values() if v > 0), "tests": len(lv["tests"]),
            "kill_tests": len(lv["kill_tests"]), "kills": len(lv["kills"]), "unique": len(lv["unique_kills"]),
            "survivors": len(lv["survivors"]), "score": lv["score"], "shadow": len(lv["shadow"])}


def median(xs):

    """Purpose: The median of a list, or None when it is empty."""
    return statistics.median(xs) if xs else None


def dump(obj):

    """Purpose: Deterministic JSON: sorted keys, sets as sorted lists."""
    def conv(o):
        if isinstance(o, set):
            return sorted(o)
        if isinstance(o, tuple):
            return list(o)
        raise TypeError(type(o))
    return json.dumps(obj, indent=1, sort_keys=True, default=conv, ensure_ascii=False) + "\n"
