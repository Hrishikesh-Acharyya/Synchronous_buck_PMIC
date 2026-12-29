#!/usr/bin/env python3
#
# Filename:         trace_matrix.py
#
# File Description: Builds the requirements traceability matrix from the
#                   requirement tables (requirements/*.json) and the
#                   evidence already recorded - no simulation, no AI - and
#                   writes it to build/trace_matrix/ (not committed):
#                     index.md      per module: requirements, how many have a
#                                   confirmed assertion, are exercised, have
#                                   a kill, their mutation scores, shadow
#                                   agreement and orphans - the headline
#                                   numbers count confirmed links only, with
#                                   the imported (unconfirmed) figure beside
#                                   them; the stale inputs; the known limits
#                     <module>.md   the forward table (requirement ->
#                                   assertions, covers and hits, tests,
#                                   kills, unique kills, live survivors,
#                                   score, shadow model) and the backward
#                                   table (assertion, cover, test, surviving
#                                   mutant -> requirements)
#                     gaps.md       the gap report, twelve sections
#                     suggestions.md  inferred links, never counted
#                     matrix.csv    one row per requirement-evidence edge
#                     matrix.json   the whole resolved graph, with every
#                                   input file's hash and the commit
#                   A stale input does not stop the build: every stale row
#                   is flagged, and gaps.md section 8 lists them all.
#
#                   Usage: trace_matrix.py [--out DIR]
#
#                   With --record (make trace_matrix RECORD=1) a run is
#                   also kept as evidence: when the tracked inputs have no
#                   uncommitted change and make trace_check passes on the
#                   build, the whole build is copied to
#                   evidence/traceability/<date>_matrix/ with the
#                   self-check's output and a README naming the commit, and
#                   a row is added to evidence/traceability/ledger.md.
#                   Usage: trace_matrix.py --record
#
# Global variables: OUT, NEEDS_EVIDENCE, LIMITS - see below
#                   EVID_TRACE, RECORD_CLEAN - see below

import argparse
import csv
import datetime
import io
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence as E  # noqa: E402
import resolve as RS  # noqa: E402

# OUT: where the matrix is written
OUT = E.VA / "build" / "trace_matrix"
# NEEDS_EVIDENCE: the verify_by values that call for dynamic evidence - an
#                 assertion, a cover, a test
NEEDS_EVIDENCE = ("assertion", "test", "scoreboard")
# LIMITS: what the matrix does not show, stated in index.md
LIMITS = [
    "**No formal verification.** No property in this flow is proved: there is no SymbiYosys or other "
    "formal run anywhere in the repository. Every assertion is checked only on the clocks a simulation "
    "reached, so an assertion that never failed holds on those runs, not in general. The formal column "
    "is kept and is empty.",
    "**Imported links are unconfirmed.** Every link the seeding read from a gated AI record "
    "(expand_checkers clause tables, shadow-model runs, kept trace-mined properties) is shown beside the "
    "headline, never in it, until the designer sets confirmed: true. Inferred links (suggestions.md) are "
    "never counted at all.",
    "**The requirement tables are a seeded first draft.** The boundaries come from the shadow-model "
    "clause segmentation; the designer has not yet reviewed them.",
    "**Per-requirement mutation scores are kill-attributed.** A requirement's mutants are the ones its "
    "assertions caught plus the live survivors of gap groups its assertions close; they are not an "
    "independently sampled fault set per requirement, and a mutant caught by several requirements' "
    "assertions counts for each.",
    "**cocotb tests are credited at suite level and through kills.** A cocotb suite's regression is one "
    "run, so cover hits credit the suite, not a test; a test is credited to a requirement only when it "
    "failed on a mutant that one of the requirement's assertions also caught. No test was rerun alone.",
    "**Cover hits are those of the newest regression build on this machine** ($TBBUILD), which may be "
    "older than the checker; every such build is listed under stale inputs.",
]
# EVID_TRACE: where recorded matrices and their ledger are kept
EVID_TRACE = E.EVID / "traceability"
# RECORD_CLEAN: the tracked paths a recorded run must have no uncommitted
#               change in, so the commit it names reproduces it
RECORD_CLEAN = ["rtl-systemverilog", "sva", "tb", "verif_automation/requirements", "verif_automation/evidence",
                "verif_automation/tools"]


def pct(n, d):

    """Purpose: n of d as a whole percentage, or - when d is 0."""
    return f"{100 * n / d:.0f}%" if d else "-"


def cell(s, width=0):

    """Purpose: Text made safe for a Markdown table cell, cut to width when given."""
    s = " ".join(str(s if s is not None else "-").split()).replace("|", "\\|")
    return s if not width or len(s) <= width else s[:width - 3] + "..."


def active(rr):

    """Purpose: True for a requirement that is not retired or waived."""
    return rr["req"].get("status") == "active"


def needs(rr):

    """Purpose: True for an active requirement whose verify_by calls for dynamic evidence."""
    return active(rr) and rr["req"]["verify_by"] in NEEDS_EVIDENCE


def gaps(tables, ev, res, stale, uncovered):

    """
    Purpose: The gap report's sections as data, each per trust level where
             the trust level matters (see gaps.md for the definitions).
    """
    reqs, back, ix = res["reqs"], res["back"], res["index"]
    nodes, hits = ix["nodes"], ix["hits"]
    g = {}
    g[1] = {lv: sorted(r for r, rr in reqs.items() if needs(rr) and not rr["levels"][lv]["asserts"]
                       and not rr["levels"][lv]["covers"] and not rr["levels"][lv]["tests"]) for lv in RS.LEVELS}
    g[2] = sorted(r for r, rr in reqs.items() if rr["levels"]["any"]["links"] and not rr["levels"]["confirmed"]["links"])
    asserts = sorted(q for q, n in nodes.items() if n["kind"] == "assertion")
    covers = sorted(q for q, n in nodes.items() if n["kind"] == "cover")
    seen = set(hits)
    g[3] = {"no_cover": [a for a in asserts if not nodes[a]["group_covers"]],
            "covers_unhit": [a for a in asserts if nodes[a]["group_covers"]
                             and all(sum(hits.get(c, {}).values()) == 0 for c in nodes[a]["group_covers"])
                             and any(c in seen for c in nodes[a]["group_covers"])],
            "covers_no_data": [a for a in asserts if nodes[a]["group_covers"]
                               and not any(c in seen for c in nodes[a]["group_covers"])],
            "zero": [c for c in covers if c in seen and sum(hits[c].values()) == 0],
            "no_data": [c for c in covers if c not in seen]}
    g[4] = {lv: sorted(r for r, rr in reqs.items() if active(rr) and rr["levels"][lv]["asserts"]
                       and not rr["levels"][lv]["kills"]) for lv in RS.LEVELS}
    g[5] = {lv: sorted(r for r, rr in reqs.items() if needs(rr) and not rr["levels"][lv]["exercised"]
                       and not rr["levels"][lv]["tests"]) for lv in RS.LEVELS}
    tests = sorted(ev["tests"]) + [f"suite:{s}" for s in sorted(E.SUITES)]
    bins = sorted(b for s in ev["bins"].values() for b in s["bins"])
    g[6] = {lv: {"asserts": [a for a in asserts if a not in back[lv]], "covers": [c for c in covers if c not in back[lv]],
                 "tests": [t for t in tests if t not in back[lv]], "bins": [b for b in bins if b not in back[lv]]}
            for lv in RS.LEVELS}
    live = sorted(mid for mid, (m, e) in res["mutants"].items() if e["state"] == "survived"
                  and e["decision"] in RS.LIVE_DECISIONS)
    g[7] = {}
    for lv in RS.LEVELS:
        mapped = set()
        for rr in reqs.values():
            mapped |= set(rr["levels"][lv]["survivors"])
        g[7][lv] = [m for m in live if m not in mapped]
    g["live"] = live
    g[8] = {"stale_reqs": sorted((r, rr["stale"]) for r, rr in reqs.items() if rr["stale"]),
            "inputs": stale, "uncovered": uncovered}
    letters = []
    for t in tables.values():
        for li in t.get("letter_ids", []):
            if not li.get("defined"):
                letters.append(li)
    g[9] = {"dangling": res["dangling"], "cited": ix["cited"], "letters": letters}
    g[10] = sorted(r for r, rr in reqs.items() if active(rr) and rr["req"]["verify_by"] in ("static", "untestable")
                   and not rr["levels"]["any"]["static"] and not rr["req"].get("reason"))
    g[11] = {"waived": sorted(r for r, rr in reqs.items() if rr["req"].get("status") == "waived"),
             "candidates": sorted(r for r, rr in reqs.items() if rr["req"].get("waiver_candidate")),
             "crs": (tables.get("SYS") or {}).get("change_requests", [])}
    sys_reqs = [r for r, rr in reqs.items() if rr["module"] == "SYS" and active(rr) and rr["req"]["verify_by"] != "none"]
    g[12] = {"unallocated": sorted(r for r in sys_reqs if not reqs[r]["req"].get("allocated_to")),
             "allocated_unconfirmed": sorted(r for r in sys_reqs if reqs[r]["req"].get("allocated_to")
                                             and not reqs[r]["req"].get("allocation_confirmed")),
             "no_parent": sorted(r for r, rr in reqs.items() if rr["module"] != "SYS" and active(rr)
                                 and not rr["req"].get("parent"))}
    return g


def module_rows(tables, res, g):

    """Purpose: The per-module numbers of index.md, keyed by module."""
    out = {}
    nodes = res["index"]["nodes"]
    for m in sorted(tables):
        rs = [rr for rr in res["reqs"].values() if rr["module"] == m]
        nd = [rr for rr in rs if needs(rr)]
        row = {"R": sum(1 for rr in rs if ".R" in rr["id"]), "D": sum(1 for rr in rs if ".D" in rr["id"]),
               "informative": sum(1 for rr in rs if rr["req"]["verify_by"] == "none"),
               "stale": sum(1 for rr in rs if rr["stale"]), "waived": sum(1 for rr in rs if rr["req"]["status"] == "waived"),
               "needs": len(nd)}
        for lv in RS.LEVELS:
            scores = [rr["levels"][lv]["score"] for rr in nd if rr["levels"][lv]["score"] is not None]
            row[lv] = {"asserted": sum(1 for rr in nd if rr["levels"][lv]["asserts"]),
                       "exercised": sum(1 for rr in nd if rr["levels"][lv]["exercised"]),
                       "killed": sum(1 for rr in nd if rr["levels"][lv]["kills"]),
                       "shadow": sum(1 for rr in rs if rr["levels"][lv]["shadow"]),
                       "median": RS.median(scores), "min": min(scores) if scores else None,
                       "orphan_a": sum(1 for a in g[6][lv]["asserts"] if nodes[a]["module"] == m),
                       "orphan_c": sum(1 for c in g[6][lv]["covers"] if nodes[c]["module"] == m)}
        out[m] = row
    return out


def score_text(v):

    """Purpose: A score for a table cell."""
    return "-" if v is None else f"{v:.0f}%"


def write_index(out, tables, ev, res, g, rows):

    """Purpose: index.md - the headline numbers, the gap totals, the inputs' standing and the limits."""
    nodes = res["index"]["nodes"]
    lines = ["# Requirements traceability matrix", "",
             f"Built by `tools/traceability/trace_matrix.py` at commit {ev['head']} from "
             f"`requirements/*.json` ({len(res['reqs'])} requirements in {len(tables)} tables) and the "
             f"records in `evidence/` and `$TBBUILD`. No simulation was run for it.", "",
             "Headline numbers count **confirmed links only**. The figure in brackets also counts the "
             "imported links - read from gated AI records and **not yet confirmed** by the designer. "
             "Inferred links are never counted (`suggestions.md`).", "",
             "Of a module's requirements, the percentages are over those whose `verify_by` calls for "
             "dynamic evidence (assertion, test, scoreboard); informative, static, cross-module and "
             "untestable ones are counted apart.", "",
             "| Module | R | D | Needs evidence | Informative | Stale | Waived | With an assertion | Exercised (cover hit) "
             "| With a kill | Score median / min | Shadow-modelled | Orphan assertions / covers |",
             "|---|---:|---:|---:|---:|---:|---:|---|---|---|---|---|---|"]

    def both(row, key, d):
        return f"{pct(row['confirmed'][key], d)} ({pct(row['any'][key], d)})"

    for m, row in rows.items():
        n = row["needs"]
        lines.append(f"| [{m}]({m}.md) | {row['R']} | {row['D']} | {n} | {row['informative']} | {row['stale']} | "
                     f"{row['waived']} | {both(row, 'asserted', n)} | {both(row, 'exercised', n)} | "
                     f"{both(row, 'killed', n)} | {score_text(row['confirmed']['median'])} / "
                     f"{score_text(row['confirmed']['min'])} ({score_text(row['any']['median'])} / "
                     f"{score_text(row['any']['min'])}) | {pct(row['confirmed']['shadow'], row['R'] + row['D'])} "
                     f"({pct(row['any']['shadow'], row['R'] + row['D'])}) | {row['confirmed']['orphan_a']} / "
                     f"{row['confirmed']['orphan_c']} ({row['any']['orphan_a']} / {row['any']['orphan_c']}) |")
    tot = {k: sum(r[k] for r in rows.values()) for k in ("R", "D", "needs", "informative", "stale", "waived")}
    lines += ["", f"Totals: {tot['R']} contract and system requirements, {tot['D']} derived; {tot['needs']} call for "
              f"dynamic evidence, {tot['informative']} are informative, {tot['stale']} stale, {tot['waived']} waived.", ""]
    mapped = {mid for rr in res["reqs"].values() for mid in rr["levels"]["any"]["survivors"]}
    lines += [f"Mutation scores: of {len(g['live'])} live survivors (not decided equivalent), {len(mapped)} sit in a "
              "gap-closure group whose checks link to a requirement; the rest count against no requirement, so a "
              "score reads 100% wherever none is mapped. Read the scores with gap 7.", ""]
    lines += ["## Gaps", "", "Each is a section of [gaps.md](gaps.md), with every id.", "",
              "| # | Gap | Confirmed (headline) | With imported links (unconfirmed) |", "|---|---|---:|---:|"]
    lines.append(f"| 1 | requirements that call for evidence with no assertion, cover or test | {len(g[1]['confirmed'])} | {len(g[1]['any'])} |")
    lines.append(f"| 2 | requirements whose only links are imported (unconfirmed) | {len(g[2])} | - |")
    lines.append(f"| 3 | assertions whose paired covers never hit / with no cover / covers at zero | "
                 f"{len(g[3]['covers_unhit'])} / {len(g[3]['no_cover'])} / {len(g[3]['zero'])} | - |")
    lines.append(f"| 4 | requirements whose assertions killed no mutant | {len(g[4]['confirmed'])} | {len(g[4]['any'])} |")
    lines.append(f"| 5 | requirements no test exercises (no cover hit) | {len(g[5]['confirmed'])} | {len(g[5]['any'])} |")
    lines.append(f"| 6 | assertions / covers tracing to no requirement | {len(g[6]['confirmed']['asserts'])} / "
                 f"{len(g[6]['confirmed']['covers'])} | {len(g[6]['any']['asserts'])} / {len(g[6]['any']['covers'])} |")
    lines.append(f"| 6 | tests / functional bins tracing to no requirement | {len(g[6]['confirmed']['tests'])} / "
                 f"{len(g[6]['confirmed']['bins'])} | {len(g[6]['any']['tests'])} / {len(g[6]['any']['bins'])} |")
    lines.append(f"| 7 | live survivors mapped to no requirement (of {len(g['live'])} live) | {len(g[7]['confirmed'])} | {len(g[7]['any'])} |")
    lines.append(f"| 8 | stale requirements / stale or missing inputs / modules with contract text no requirement quotes | "
                 f"{len(g[8]['stale_reqs'])} / {len(g[8]['inputs'])} / {len(g[8]['uncovered'])} | - |")
    lines.append(f"| 9 | dangling links / labels cited in records that no longer exist / undefined ids | "
                 f"{len(g[9]['dangling'])} / {len(g[9]['cited'])} / {len(g[9]['letters'])} | - |")
    lines.append(f"| 10 | static or untestable requirements with no static evidence and no reason | {len(g[10])} | - |")
    lines.append(f"| 11 | waived requirements / waiver candidates / change requests | {len(g[11]['waived'])} / "
                 f"{len(g[11]['candidates'])} / {len(g[11]['crs'])} | - |")
    lines.append(f"| 12 | SYS requirements unallocated / allocated but unconfirmed; module requirements with no parent | "
                 f"{len(g[12]['unallocated'])} / {len(g[12]['allocated_unconfirmed'])}; {len(g[12]['no_parent'])} | - |")
    by_sec = {}
    for n in nodes.values():
        by_sec.setdefault(n["section"], {"assertion": 0, "cover": 0})[n["kind"]] += 1
    lines += ["", "## Evidence", "",
              f"- Checkers: {len(ev['checkers'])}; PAC groups {sum(len(c['groups']) for c in ev['checkers'].values())}; "
              f"assertions {sum(1 for n in nodes.values() if n['kind'] == 'assertion')}, covers "
              f"{sum(1 for n in nodes.values() if n['kind'] == 'cover')}. By where they came from: "
              + "; ".join(f"{k} {v['assertion']} / {v['cover']}" for k, v in sorted(by_sec.items()))
              + " (assertions / covers; handwritten is everything outside a gap-closure, contract-extracted or "
              "trace-mined section, which the AI steps wrote and their gates passed).",
              f"- Mutation records: {len(ev['mutation'])} modules, "
              + ", ".join(f"{k} {v}" for k, v in sorted(_states(ev).items()))
              + f". Bare labels read as more than one checker's: {res['index']['ambiguous']} kill attributions.",
              f"- Regression builds read: {len(ev['regression'])} under $TBBUILD; tests {len(ev['tests'])} "
              f"({sum(1 for t in ev['tests'].values() if t['kind'] == 'cocotb')} cocotb).",
              f"- Functional coverage bins: " + ", ".join(f"{s} {len(v['bins'])}" for s, v in sorted(ev['bins'].items()))
              + " (soak coverage XML).",
              f"- Shadow-model runs: {len(ev['shadow'])}; trace-mining runs {len(ev['mine'])}; gap-closure runs "
              f"(gate passed) {len(ev['close_gaps'])}; expand_checkers runs {len(ev['expand'])}.",
              f"- Lint: `{ev['lint'].get('file', '-')}`, {ev['lint'].get('errors')} errors, "
              f"{ev['lint'].get('warnings')} warnings at {ev['lint'].get('commit')}.",
              "- Formal: none.", ""]
    lines += ["## Stale and missing inputs", ""]
    lines += [f"- {s['kind']}, {s['unit']}: {s['what']}" for s in g[8]["inputs"]] or ["None."]
    lines += ["", "## Known limits", ""] + [f"- {x}" for x in LIMITS] + [""]
    (out / "index.md").write_text("\n".join(lines) + "\n")


def _states(ev):

    """Purpose: Mutants by present state over every record."""
    c = {}
    for rec in ev["mutation"].values():
        for e in rec["mutants"].values():
            c[e["state"]] = c.get(e["state"], 0) + 1
    return c


def write_module(out, m, table, ev, res, g):

    """Purpose: <module>.md - the forward and backward tables of one module."""
    reqs = [res["reqs"][r["id"]] for r in table["requirements"]]
    nodes, hits = res["index"]["nodes"], res["index"]["hits"]
    stale_in = [s for s in g[8]["inputs"] if s["unit"] == m or s["unit"].startswith(f"sv/{m}")]
    lines = [f"# {m}", "", cell(table.get("generated", "")), ""]
    if stale_in:
        lines += ["**Stale inputs:**", ""] + [f"- {s['kind']}: {s['what']}" for s in stale_in] + [""]
    lines += ["## Forward: requirement -> evidence", "",
              "Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. "
              "Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a "
              "paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions "
              "caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: "
              "the shadow model agreed with the RTL on it.", "",
              "| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for rr in reqs:
        r = rr["req"]
        c, a = RS.summarise(rr, "confirmed"), RS.summarise(rr, "any")
        status = r["status"] + (" STALE" if rr["stale"] else "")
        lines.append(
            f"| {rr['id']} | {r['verify_by']} | {status} | {cell(r['text'], 90)} | {c['asserts']} ({a['asserts']}) | "
            f"{c['covers_hit']}/{c['covers']} ({a['covers_hit']}/{a['covers']}) | {c['tests'] + c['kill_tests']} "
            f"({a['tests'] + a['kill_tests']}) | {c['kills']}/{c['unique']} ({a['kills']}/{a['unique']}) | "
            f"{c['survivors']} ({a['survivors']}) | {score_text(c['score'])} ({score_text(a['score'])}) | "
            f"{'yes' if c['shadow'] else '-'} ({'yes' if a['shadow'] else '-'}) |")
    lines += ["", "## Requirement detail", ""]
    for rr in reqs:
        r, lv = rr["req"], rr["levels"]["any"]
        lines += [f"### {rr['id']}", "", f"`{r['source']}` - {r['kind']}, verify by {r['verify_by']} "
                  f"({cell(r.get('verify_by_basis', ''))})" + (f" - **stale: {rr['stale']}**" if rr["stale"] else ""),
                  "", f"> {cell(r['text'])}", ""]
        if r.get("aliases"):
            lines.append("Aliases: " + ", ".join(f"`{x}`" for x in r["aliases"]))
        if r.get("parent"):
            lines.append("Parent: " + ", ".join(r["parent"]))
        if lv["asserts"]:
            lines.append("Assertions (imported, unconfirmed unless marked): " + ", ".join(
                f"`{x}`" + (" (confirmed)" if x in rr["levels"]["confirmed"]["asserts"] else "") for x in lv["asserts"]))
        if lv["covers"]:
            lines.append("Covers: " + ", ".join(f"`{x}` {lv['cover_hits'][x]}" for x in lv["covers"]))
        if lv["tests"] or lv["kill_tests"]:
            lines.append(f"Tests: {', '.join(lv['tests']) or '-'}; through kills: {len(lv['kill_tests'])} cocotb tests")
        if lv["survivors"]:
            lines.append("Live survivors: " + ", ".join(lv["survivors"]))
        if lv["shadow"]:
            note = next((ln.get("note", "") for ln in r["links"] if ln["kind"] == "shadow"), "")
            lines.append(f"Shadow model: {', '.join(lv['shadow'])} - {note}")
        lines.append("")
    lines += ["## Backward: evidence -> requirements", "",
              "Requirements in brackets trace through imported, unconfirmed links only.", "",
              "| Evidence | Kind | Section | Hits | Kills | Requirements |", "|---|---|---|---:|---:|---|"]
    back_c, back_a = res["back"]["confirmed"], res["back"]["any"]
    for q in sorted(q for q, n in nodes.items() if n["module"] == m):
        n = nodes[q]
        conf = sorted(back_c.get(q, set()))
        imp = sorted(back_a.get(q, set()) - set(conf))
        hit = sum(hits.get(q, {}).values()) if n["kind"] == "cover" else ""
        kills = len(res["index"]["kills_of"].get(q, set())) if n["kind"] == "assertion" else ""
        reqcell = ", ".join(conf) + (f" ({', '.join(imp)})" if imp else "") if conf or imp else "**none**"
        lines.append(f"| `{n['label']}` | {n['kind']} | {n['section']} | {hit} | {kills} | {reqcell} |")
    surv = [mid for mid in g["live"] if res["mutants"][mid][0] == m]
    if surv:
        lines += ["", "Live survivors (not decided equivalent):", "", "| Mutant | Decision | Requirements |",
                  "|---|---|---|"]
        for mid in surv:
            conf = sorted(r for r, rr in res["reqs"].items() if mid in rr["levels"]["confirmed"]["survivors"])
            imp = sorted(r for r, rr in res["reqs"].items() if mid in rr["levels"]["any"]["survivors"] and r not in conf)
            lines.append(f"| `{mid}` | {res['mutants'][mid][1]['decision'] or 'undecided'} | "
                         + (", ".join(conf) + (f" ({', '.join(imp)})" if imp else "") if conf or imp else "**none**") + " |")
    (out / f"{m}.md").write_text("\n".join(lines) + "\n")


def write_gaps(out, ev, res, g):

    """Purpose: gaps.md - every gap section with its ids."""
    nodes = res["index"]["nodes"]

    def two(title, what, data):
        sec = [f"## {title}", "", what, "", f"Confirmed (headline): {len(data['confirmed'])}; with imported links: "
               f"{len(data['any'])}.", ""]
        sec += [f"- {x}" for x in data["any"]] if data["any"] else []
        extra = sorted(set(data["confirmed"]) - set(data["any"]))
        if extra:
            sec += ["", f"Also, on confirmed links only ({len(extra)} more): " + ", ".join(extra)]
        return sec + [""]

    lines = ["# Gap report", "", f"At commit {ev['head']}. Built from the requirement tables and the recorded evidence; "
             "see index.md for the known limits.", ""]
    lines += two("1. Requirements with no assertion, cover or test",
                 "Active requirements whose verify_by is assertion, test or scoreboard and that no assertion, cover "
                 "or test is linked to. The list is the requirements still unlinked when imported links count.", g[1])
    lines += ["## 2. Requirements whose only links are imported (unconfirmed)", "",
              f"{len(g[2])} requirements: every one of their links was read from a gated AI record and none is "
              "confirmed yet.", "", ", ".join(g[2]) or "None.", ""]
    lines += ["## 3. Non-vacuity", "", "Assertions whose PAC group has no cover; assertions whose paired covers were "
              "never hit in any regression build read; covers at zero; covers no build reports (no hit data).", ""]
    for k, title in (("no_cover", "Assertions with no cover in their group"),
                     ("covers_unhit", "Assertions whose paired covers were never hit"),
                     ("covers_no_data", "Assertions whose paired covers no build reports"),
                     ("zero", "Covers at zero hits"), ("no_data", "Covers no build reports")):
        lines += [f"### {title} ({len(g[3][k])})", ""] + [f"- `{x}` ({nodes[x]['section']})" for x in g[3][k]] + [""]
    lines += two("4. Requirements whose assertions killed no mutant",
                 "Requirements with at least one linked assertion of which none caught a mutant in the records: the "
                 "check discriminates nothing the mutants try.", g[4])
    lines += two("5. Requirements no test exercises",
                 "Requirements that call for evidence with no paired cover hit in any regression build read and no "
                 "test linked.", g[5])
    lines += ["## 6. Evidence tracing to no requirement (orphans)", "",
              "With imported links counted; on confirmed links only every item is an orphan until links are "
              "confirmed. Split by where the check came from.", ""]
    orph = g[6]["any"]
    for kind in ("asserts", "covers"):
        by = {}
        for q in orph[kind]:
            by.setdefault(nodes[q]["section"], []).append(q)
        lines += [f"### {'Assertions' if kind == 'asserts' else 'Covers'} ({len(orph[kind])})", ""]
        for sec in sorted(by):
            lines += [f"- {sec} ({len(by[sec])}): " + ", ".join(f"`{q}`" for q in by[sec])]
        lines.append("")
    lines += [f"### Tests ({len(orph['tests'])})", "", ", ".join(f"`{t}`" for t in orph["tests"]) or "None.", ""]
    points = {}
    for b in orph["bins"]:
        points.setdefault(b.split("[")[0], 0)
        points[b.split("[")[0]] += 1
    lines += [f"### Functional coverage bins ({len(orph['bins'])})", "",
              "No requirement links a bin yet; by coverpoint:", ""] + [f"- `{p}`: {n} bins" for p, n in sorted(points.items())] + [""]
    lines += ["## 7. Live survivors mapped to no requirement", "",
              f"{len(g['live'])} live survivors (survived and not decided equivalent: undecided, gap or accepted). Mapped means a gap-closure "
              f"group holding the mutant names a check that is linked to a requirement. Confirmed: "
              f"{len(g[7]['confirmed'])}; with imported links: {len(g[7]['any'])}.", ""]
    by = {}
    for mid in g[7]["any"]:
        by.setdefault(res["mutants"][mid][0], []).append(mid)
    lines += [f"- {m} ({len(v)}): " + ", ".join(f"`{x}`" for x in v) for m, v in sorted(by.items())] + [""]
    lines += ["## 8. Stale requirements and stale inputs", "", f"### Requirements whose quote is gone ({len(g[8]['stale_reqs'])})", ""]
    lines += [f"- {r}: {why}" for r, why in g[8]["stale_reqs"]] or ["None."]
    lines += ["", f"### Stale or missing inputs ({len(g[8]['inputs'])})", ""]
    lines += [f"- {s['kind']}, {s['unit']}: {s['what']}" for s in g[8]["inputs"]] or ["None."]
    lines += ["", f"### Contract text at HEAD that no requirement quotes ({len(g[8]['uncovered'])} modules)", "",
              "New or unsegmented contract text: a requirement is missing for it, or the text is not one.", ""]
    for m, u in sorted(g[8]["uncovered"].items()):
        for s in u["description"]:
            lines.append(f"- {m}, description: \"{cell(s, 200)}\"")
        for f in u["fields"]:
            lines.append(f"- {m}, {f['source']}: \"{cell(f['text'], 200)}\"")
    lines += ["", "## 9. Dangling references and undefined ids", "", f"### Links whose target does not exist ({len(g[9]['dangling'])})", ""]
    lines += [f"- {d['req']} -> {d['kind']} `{d['to']}` (from {d['from']})" for d in g[9]["dangling"]] or ["None."]
    lines += ["", f"### Labels cited in records that no checker has ({len(g[9]['cited'])})", ""]
    lines += [f"- `{lb}` in {src} ({what})" for src, what, lb in g[9]["cited"]] or ["None."]
    lines += ["", f"### Ids cited but defined nowhere ({len(g[9]['letters'])})", "",
              "The reg_file letter ids: the handwritten reg_file checker and two host_if tests cite them; no file in "
              "the tree or its history defines them. Kept as aliases with nothing to resolve to (resolves_to).", ""]
    for li in g[9]["letters"]:
        where = "; ".join(f"{w['file']}:{w['line']} ({w['what']})" for w in li["cited_by"])
        lines.append(f"- {li['id']}: cited at {where}; resolves to {', '.join(li['resolves_to']) or 'nothing'}")
    lines += ["", f"## 10. Static or untestable requirements with no static evidence and no reason ({len(g[10])})", "",
              "verify_by static or untestable, with no static link and no reason field written by the designer.", "",
              ", ".join(g[10]) or "None.", ""]
    lines += ["## 11. Waived requirements and waiver candidates", "", f"Waived: {', '.join(g[11]['waived']) or 'none'}.", "",
              f"Waiver candidates (README known issues): {', '.join(g[11]['candidates']) or 'none'}.", "",
              "RTL change requests (evidence/rtl_change_requests.md), each a candidate waiver or fix:", ""]
    lines += [f"- {c['id']} ({cell(c.get('status', ''), 60)}): {cell(c.get('request', ''), 160)}" for c in g[11]["crs"]]
    lines += ["", "## 12. Allocation (informational)", "",
              f"SYS requirements with no allocated module requirement ({len(g[12]['unallocated'])}): "
              f"{', '.join(g[12]['unallocated']) or 'none'}.", "",
              f"SYS requirements allocated but not confirmed ({len(g[12]['allocated_unconfirmed'])}): "
              f"{', '.join(g[12]['allocated_unconfirmed']) or 'none'}.", "",
              f"Module requirements with no parent: {len(g[12]['no_parent'])} (listed in matrix.json).", ""]
    (out / "gaps.md").write_text("\n".join(lines) + "\n")


def write_suggestions(out, sug):

    """Purpose: suggestions.md - inferred links for the designer to look at; never counted."""
    lines = ["# Suggested links (inferred - never counted)", "",
             "For every PAC group none of whose labels traces to a requirement, the requirements of the same "
             "module whose quote shares the most words with the group's Purpose text (Jaccard >= 0.12, top 3). A "
             "suggestion is a lead for the designer, not a link: to make it one, add it to the requirement's "
             "links with how: explicit.", "", "| Module | Group | Section | Line | Labels | Suggested |", "|---|---|---|---:|---|---|"]
    for s in sug:
        sg = ", ".join(f"{rid} ({j})" for j, rid in s["suggest"]) or "-"
        lines.append(f"| {s['module']} | {s['group']} | {s['section']} | {s['line']} | "
                     f"{cell(', '.join(q.split(':', 1)[1] for q in s['labels']), 120)} | {sg} |")
    (out / "suggestions.md").write_text("\n".join(lines) + "\n")


def write_csv(out, res):

    """Purpose: matrix.csv - one row per requirement-evidence edge, stored or derived."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["req_id", "module", "evidence_kind", "evidence_id", "how", "confirmed", "cover_hits", "kills",
                "source_record"])
    hits, kills_of = res["index"]["hits"], res["index"]["kills_of"]
    for rid in sorted(res["reqs"]):
        rr = res["reqs"][rid]
        conf = rr["levels"]["confirmed"]
        for ln in sorted(rr["req"]["links"], key=lambda x: (x["kind"], x["to"])):
            q = ln["to"]
            w.writerow([rid, rr["module"], ln["kind"], q, ln["how"], str(bool(ln.get("confirmed"))).lower(),
                        sum(hits.get(q, {}).values()) if ln["kind"] == "cover" else "",
                        len(kills_of.get(q, set())) if ln["kind"] == "assertion" else "", ln.get("from", "")])
        lv = rr["levels"]["any"]
        linked = {ln["to"] for ln in rr["req"]["links"]}
        for c in lv["covers"]:
            if c not in linked:
                w.writerow([rid, rr["module"], "cover", c, "paired", str(c in conf["covers"]).lower(),
                            lv["cover_hits"][c], "", "PAC group of a linked assertion"])
        for t in lv["tests"]:
            w.writerow([rid, rr["module"], "test", t, "via_cover", str(t in conf["tests"]).lower(), "", "", "regression cover hits"])
        for t in lv["kill_tests"]:
            w.writerow([rid, rr["module"], "test", t, "via_kill", str(t in conf["kill_tests"]).lower(), "", "",
                        "mutation records killed_by.tests"])
    (out / "matrix.csv").write_text(buf.getvalue())


def write_json(out, tables, ev, res, g, stale, uncovered, sug):

    """Purpose: matrix.json - the resolved graph with its provenance."""
    doc = {"commit": ev["head"], "tool": "tools/traceability/trace_matrix.py",
           "inputs": dict(sorted(E.INPUTS.items())),
           "tables": {m: {"generated": t.get("generated"), "contract_commit": t.get("contract_commit"),
                          "requirements": len(t["requirements"])} for m, t in sorted(tables.items())},
           "requirements": {rid: {"module": rr["module"], "stale": rr["stale"], "source": rr["req"]["source"],
                                  "kind": rr["req"]["kind"], "verify_by": rr["req"]["verify_by"],
                                  "status": rr["req"]["status"], "levels": rr["levels"]}
                            for rid, rr in sorted(res["reqs"].items())},
           "evidence": {q: {k: v for k, v in n.items() if k != "purpose"} for q, n in sorted(res["index"]["nodes"].items())},
           "cover_hits": res["index"]["hits"],
           "backward": {lv: {q: sorted(v) for q, v in sorted(res["back"][lv].items())} for lv in RS.LEVELS},
           "gaps": {str(k): v for k, v in g.items()}, "stale_inputs": stale, "uncovered_contract": uncovered,
           "suggestions": sug, "formal": None}
    (out / "matrix.json").write_text(RS.dump(doc))


def headline(tables, ev, res, g, stale):

    """
    Purpose: The few numbers a recorded run is summed up by in the ledger:
             each as (confirmed only, with imported links) where the trust
             level matters.
    """
    reqs = res["reqs"]
    nodes = res["index"]["nodes"]
    killed = sum(1 for rec in ev["mutation"].values() for e in rec["mutants"].values() if e["state"] == "killed")
    links = [ln for t in tables.values() for r in t["requirements"] for ln in r["links"]]
    return {"requirements": len(reqs), "tables": len(tables), "needs": sum(1 for rr in reqs.values() if needs(rr)),
            "stale_reqs": len(g[8]["stale_reqs"]), "waived": len(g[11]["waived"]),
            "links": len(links), "confirmed": sum(1 for ln in links if ln.get("confirmed")),
            "checkers": len(ev["checkers"]), "asserts": sum(1 for n in nodes.values() if n["kind"] == "assertion"),
            "covers": sum(1 for n in nodes.values() if n["kind"] == "cover"), "killed": killed,
            "records": len(ev["mutation"]), "builds": len(ev["regression"]),
            "g1": (len(g[1]["confirmed"]), len(g[1]["any"])), "g2": len(g[2]),
            "g4": (len(g[4]["confirmed"]), len(g[4]["any"])), "g5": (len(g[5]["confirmed"]), len(g[5]["any"])),
            "g6": ((len(g[6]["confirmed"]["asserts"]), len(g[6]["confirmed"]["covers"])),
                   (len(g[6]["any"]["asserts"]), len(g[6]["any"]["covers"]))),
            "g7": (len(g[7]["confirmed"]), len(g[7]["any"]), len(g["live"])),
            "stale_inputs": len(stale), "dangling": len(g[9]["dangling"]), "undefined": len(g[9]["letters"])}


def record_dest():

    """Purpose: The next free evidence/traceability/<date>_matrix[_n]/ folder (the date in UTC)."""
    name, n = f"{datetime.datetime.now(datetime.timezone.utc).date().isoformat()}_matrix", 1
    while (EVID_TRACE / (name if n == 1 else f"{name}_{n}")).exists():
        n += 1
    return EVID_TRACE / (name if n == 1 else f"{name}_{n}")


def record(out, ev, h):

    """
    Purpose: Keep a built matrix as evidence. Refused while a tracked input
             has uncommitted changes (the named commit must reproduce it)
             or make trace_check fails on the build. Copies the build to
             the next free evidence/traceability/<date>_matrix/, writes the
             self-check's output and a README whose first line names the
             commit, and adds a row to the ledger. Returns the folder.
    """
    dirty = E.git("status", "--porcelain", "--", *RECORD_CLEAN)
    if dirty:
        sys.exit("not recorded - uncommitted changes in the inputs:\n" + dirty)
    chk = subprocess.run([sys.executable, str(HERE / "trace_check.py")], capture_output=True, text=True)
    if chk.returncode != 0:
        print(chk.stdout)
        sys.exit("not recorded - make trace_check fails on this build")
    verdict = chk.stdout.strip().splitlines()[-1]
    dest = record_dest()
    shutil.copytree(out, dest)
    date = dest.name[:10]
    (dest / "trace_check.txt").write_text(f"make trace_check at commit {ev['head']}\n\n{chk.stdout}")
    g1, g4, g5, g6, g7 = h["g1"], h["g4"], h["g5"], h["g6"], h["g7"]
    (dest / "README.md").write_text("\n".join([
        f"# Traceability matrix at commit {ev['head']}, recorded {date}", "",
        f"`make trace_matrix RECORD=1` (`tools/traceability/trace_matrix.py --record`) at commit {ev['head']}: "
        "the build of `build/trace_matrix/` copied here unchanged, with the self-check's output "
        "(`trace_check.txt`). Built from the requirement tables and the recorded evidence at that commit, and the "
        "regression results under `$TBBUILD` on the machine it ran on (their hashes are in `matrix.json`, "
        "`inputs`). No simulation was run for it.", "",
        "Start at [index.md](index.md); the gaps with every id are in [gaps.md](gaps.md).", "",
        f"- Requirements: {h['requirements']} in {h['tables']} tables, {h['needs']} calling for dynamic evidence; "
        f"{h['stale_reqs']} stale, {h['waived']} waived.",
        f"- Links: {h['links']} stored, {h['confirmed']} confirmed by the designer.",
        f"- Evidence: {h['checkers']} checkers, {h['asserts']} assertions / {h['covers']} covers; {h['killed']} killed "
        f"mutants in {h['records']} mutation records; {h['builds']} regression builds; no formal run.",
        f"- Headline gaps, confirmed links only (with the imported links in brackets): no assertion, cover or "
        f"test {g1[0]} ({g1[1]}); assertions killed nothing {g4[0]} ({g4[1]}); untested {g5[0]} ({g5[1]}); "
        f"orphan assertions / covers {g6[0][0]} / {g6[0][1]} ({g6[1][0]} / {g6[1][1]}); live survivors mapped to "
        f"no requirement {g7[0]} ({g7[1]}) of {g7[2]}. Only imported links: {h['g2']}.",
        f"- Stale or missing inputs: {h['stale_inputs']} (gaps.md section 8). Self-check: {verdict}", ""]))
    ledger = EVID_TRACE / "ledger.md"
    if not ledger.exists():
        ledger.write_text(
            "# Traceability matrix ledger\n\nOne row per recorded run of `make trace_matrix RECORD=1`, oldest "
            "first. Each run's whole matrix - index, per-module tables, gap report, csv, json with every input's "
            "hash - and its self-check are in the folder named in its row. The matrix is deterministic: no AI, no "
            "simulation. Gap numbers are confirmed links only, with the imported (unconfirmed) links in brackets; "
            "the gap numbers are those of `gaps.md`.\n\n"
            "| Run | Date | Commit | Folder | Requirements | Links confirmed | Evidence | Gap 1 no evidence | "
            "Gap 2 only imported | Gap 4 killed nothing | Gap 5 untested | Gap 6 orphan assertions / covers | "
            "Gap 7 unmapped survivors | Stale inputs | Self-check |\n"
            "|---|---|---|---|---:|---:|---|---|---:|---|---|---|---|---:|---|\n")
    rows = sum(1 for line in ledger.read_text().splitlines() if line.startswith("| T"))
    with ledger.open("a") as f:
        f.write(f"| T{rows + 1} | {date} | {ev['head']} | `{dest.name}/` | {h['requirements']} ({h['needs']} need "
                f"evidence) | {h['confirmed']} of {h['links']} | {h['asserts']} assertions / {h['covers']} covers, "
                f"{h['killed']} killed mutants, {h['builds']} builds | {g1[0]} ({g1[1]}) | {h['g2']} | {g4[0]} ({g4[1]}) "
                f"| {g5[0]} ({g5[1]}) | {g6[0][0]} / {g6[0][1]} ({g6[1][0]} / {g6[1][1]}) | {g7[0]} ({g7[1]}) of "
                f"{g7[2]} | {h['stale_inputs']} | {verdict.split(': ', 1)[-1]} |\n")
    print(f"recorded: {dest.relative_to(E.REPO)}, ledger row T{rows + 1}")
    return dest


def main():

    """Purpose: Build the matrix and print the headline numbers; with --record, keep it as evidence."""
    ap = argparse.ArgumentParser(description="Build the requirements traceability matrix (no simulation).")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--record", action="store_true",
                    help="also keep the build in evidence/traceability/ with a ledger row (default --out only)")
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    if args.record and out.resolve() != OUT.resolve():
        sys.exit("--record keeps the default build (build/trace_matrix/) only")
    tables, problems = RS.load_tables()
    if not tables:
        sys.exit("no requirement tables in requirements/ - run make trace_seed first")
    ev = RS.load_evidence()
    res = RS.resolve(tables, ev)
    stale = RS.stale_inputs(tables, ev)
    uncovered = RS.uncovered_contract(tables, ev)
    g = gaps(tables, ev, res, stale, uncovered)
    sug = RS.suggestions(tables, ev, res)
    rows = module_rows(tables, res, g)
    out.mkdir(parents=True, exist_ok=True)
    write_index(out, tables, ev, res, g, rows)
    for m, t in sorted(tables.items()):
        write_module(out, m, t, ev, res, g)
    write_gaps(out, ev, res, g)
    write_suggestions(out, sug)
    write_csv(out, res)
    write_json(out, tables, ev, res, g, stale, uncovered, sug)
    for p in problems:
        print(f"table problem: {p}")
    needing = sum(1 for rr in res["reqs"].values() if needs(rr))
    print(f"trace matrix at {ev['head']}: {len(res['reqs'])} requirements ({needing} call for evidence), "
          f"{len(res['index']['nodes'])} assertions and covers")
    print(f"  headline (confirmed links only), then with imported links (unconfirmed):")
    print(f"  no assertion/cover/test   {len(g[1]['confirmed']):4d}  {len(g[1]['any']):4d}")
    print(f"  only unconfirmed links    {len(g[2]):4d}")
    print(f"  assertions killed nothing {len(g[4]['confirmed']):4d}  {len(g[4]['any']):4d}")
    print(f"  untested (no cover hit)   {len(g[5]['confirmed']):4d}  {len(g[5]['any']):4d}")
    print(f"  orphan assertions/covers  {len(g[6]['confirmed']['asserts'])}/{len(g[6]['confirmed']['covers'])}  "
          f"{len(g[6]['any']['asserts'])}/{len(g[6]['any']['covers'])}")
    print(f"  stale requirements {len(g[8]['stale_reqs'])}, stale or missing inputs {len(g[8]['inputs'])}, "
          f"dangling links {len(g[9]['dangling'])}, undefined ids {len(g[9]['letters'])}")
    print(f"written to {out.relative_to(E.REPO) if out.is_relative_to(E.REPO) else out}")
    if args.record:
        record(out, ev, headline(tables, ev, res, g, stale))


if __name__ == "__main__":
    main()
