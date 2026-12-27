#!/usr/bin/env python3
#
# Filename:         seed.py
#
# File Description: Seeds the requirement tables in
#                   verif_automation/requirements/ - a generated first draft
#                   for the designer to review, never the final word. A
#                   table that exists is left alone: the seeding runs once
#                   per module, and from then on the table is the
#                   designer's, edited by hand.
#
#                   Module requirements, <module>.R<nnn>, in this order:
#                     1. every clause of the module's newest shadow-model run
#                        whose gate passed - the finest segmentation of the
#                        contract, each quote verbatim, each already proved
#                        a quote by that run's gate; a register-map row of
#                        reg_file's description gets source regmap:<address>
#                     2. every clause of the module's newest expand_checkers
#                        run that no shadow clause contains or is contained
#                        in (all of pmic_top's, which has no shadow run)
#                   Derived requirements, <module>.D<nnn>: one per
#                   trace-mined PAC group in the module's checker whose
#                   assertion is the property of a candidate the
#                   mine_traces gate kept - the promise is the agent's
#                   purpose text, with the mined rule and the reason it was
#                   judged intended.
#                   System requirements, SYS.R<nnn> (system.json): the
#                   statements of the README's Digital Supervisor section
#                   (all but its verification-status table, README_SKIP) -
#                   the ones that promise behaviour of the whole supervisor,
#                   and the introduction and structure as informative - and the
#                   register-map rows that present another module's state
#                   (allocated to the reg_file requirement with the same
#                   quote). The README's known issues are marked as waiver
#                   candidates; the change requests R1-R6 are listed beside
#                   them. Nothing is waived by the seeding.
#
#                   Links, all imported and unconfirmed:
#                     - expand_checkers: the clause's existing, added_asserts
#                       and added_covers labels, to every requirement the
#                       clause was merged into
#                     - shadow model: the run that modelled the clause, with
#                       its harness size, when the clause was modelled
#                     - mine_traces: the kept property's assertion and the
#                       covers of its group, to its derived requirement
#                   Aliases: every per-run clause id whose quote is the same
#                   clause (shadow:<run>:<Cn>, expand:<run>:<Cn>), and for
#                   reg_file the letter ids the checker cites, kept as
#                   undefined ids (letter_ids).
#
#                   kind and verify_by are a first guess from the clause
#                   tables: an expand_checkers status where one matched,
#                   else the shadow status, and for a clause the shadow
#                   model left out, the reason it gave (a title or a
#                   rationale promises nothing; an elaboration fact is
#                   static; a statement about the system around the unit is
#                   cross_module). Each requirement says which in
#                   verify_by_basis.
#
#                   Usage: seed.py [--modules a,b] [--out DIR] [--force]
#                     default: every module with a clause table, and SYS
#                     --force  write a table even if it exists (to a
#                              scratch --out only; refused for the real
#                              requirements folder)
#
# Global variables: OUT, NOTE, EXPAND_VERIFY, NOT_MODELLED, README_SKIP,
#                   REGMAP_ROW - see below

import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence as E  # noqa: E402
import schema as S  # noqa: E402

# OUT: where the requirement tables are kept
OUT = E.VA / "requirements"
# NOTE: the generated note every seeded table carries
NOTE = ("Seeded by tools/traceability/seed.py at commit {commit} from {sources}. A generated first draft for "
        "the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed "
        "until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement "
        "that is not one, and give each new requirement the number in next_id.")
# EXPAND_VERIFY: an expand_checkers clause status -> verify_by
EXPAND_VERIFY = {"already_checked": "assertion", "added": "assertion", "needs_stimulus": "assertion",
                 "needs_dut_port": "assertion", "scoreboard": "scoreboard", "cross_module": "cross_module",
                 "static": "static", "untestable": "untestable"}
# NOT_MODELLED: the shadow model's reason for leaving a clause out -> verify_by, first match wins
NOT_MODELLED = ((re.compile(r"(?i)\btitle\b|\brationale\b|\breason for\b|\badvice\b|\bintent\b"), "none"),
                (re.compile(r"(?i)\belaboration\b|\bwidth\b|parameter defaults"), "static"),
                (re.compile(r"(?i)\bsystem\b|pmic_top|outside this|elsewhere|\bboard\b|\bsources\b"), "cross_module"))
# README_SKIP: README subsections that report verification status rather than
#              state intent - the matrix is the evidence for those, not a source
README_SKIP = ("Verification so far",)
# REGMAP_ROW: a register-map row of reg_file's description: its address (or address range) first
REGMAP_ROW = re.compile(r"^(0x[0-9A-F]{2}(?:-0x[0-9A-F]{2})?)\s+[A-Z]")


def kind_of(source, verify_by):

    """Purpose: A requirement's kind from its source and verify_by."""
    if verify_by == "none":
        return "informative"
    if source.startswith("regmap:"):
        return "register"
    return {"port": "interface", "param": "parameter"}.get(source.split(":")[0], "functional")


def shadow_verify(clause):

    """Purpose: (verify_by, basis) of a shadow clause with no expand_checkers clause."""
    if clause["status"] in ("modelled", "left_undefined"):
        return "assertion", f"shadow status {clause['status']}"
    for rx, v in NOT_MODELLED:
        if rx.search(clause.get("how", "")):
            return v, f"shadow not_modelled: {S.normalise(clause.get('how', ''))[:80]}"
    return "assertion", f"shadow not_modelled: {S.normalise(clause.get('how', ''))[:80]}"


def requirement(rid, source, text, verify_by, basis, origin):

    """Purpose: A new requirement record in the stored form."""
    return {"id": rid, "source": source, "text": text, "fingerprint": S.fingerprint(text),
            "kind": kind_of(source, verify_by), "verify_by": verify_by, "verify_by_basis": basis,
            "origin": origin, "aliases": [], "parent": [], "status": "active", "waiver": None, "links": []}


def add_link(req, ln):

    """Purpose: Add a link to a requirement unless the same target and kind is there already."""
    if not any(x["to"] == ln["to"] and x["kind"] == ln["kind"] for x in req["links"]):
        req["links"].append(ln)


def merge_key(source):

    """Purpose: The contract field a source is in - a regmap row is part of the description."""
    return "description" if source.startswith("regmap:") else source


def seed_module(module, ev, commit):

    """
    Purpose: The seeded table of one module, from its clause tables and its
             checker (see the file description). Returns None when the
             module has neither a shadow nor an expand_checkers run.
    """
    shadow = E.latest_per_unit(ev["shadow"]).get(module)
    expand = E.latest_per_unit(ev["expand"]).get(module)
    if not shadow and not expand:
        return None
    sva = f"{module}_sva"
    reqs, n, sources = [], 0, []
    if shadow:
        sources.append(f"evidence/ai_runs/{shadow['folder']} ({len(shadow['clauses'])} clauses)")
        h = shadow.get("harness") or {}
        for c in shadow["clauses"]:
            n += 1
            source = c["source"]
            if module == "reg_file" and source == "description":
                m = REGMAP_ROW.match(S.normalise(c["text"]))
                if m:
                    source = f"regmap:{m.group(1)}"
            v, basis = shadow_verify(c)
            r = requirement(S.make_id(module, "R", n), source, c["text"], v, basis, "shadow")
            r["aliases"].append(f"shadow:{shadow['folder']}:{c['id']}")
            if c["status"] in ("modelled", "left_undefined"):
                note = f"{c['status']}; contract at {shadow['contract_commit']}"
                if h:
                    note += f"; {h['seeds']} seeds x {h['clocks']} clocks, {h['values']} values compared"
                note += "; 0 divergences" if shadow.get("agrees") else f"; {shadow['divergences']} divergence classes"
                add_link(r, S.link(shadow["folder"], "shadow", "imported", f"evidence/ai_runs/{shadow['folder']}",
                                   note=note))
            reqs.append(r)
        # the same clause in an earlier shadow run is an alias of it
        for run in ev["shadow"]:
            if run["unit"] != module or run is shadow:
                continue
            for c in run["clauses"]:
                for r in reqs:
                    if merge_key(r["source"]) == c["source"] and S.normalise(r["text"]) == S.normalise(c["text"]):
                        r["aliases"].append(f"shadow:{run['folder']}:{c['id']}")
    if expand:
        sources.append(f"evidence/ai_runs/{expand['folder']} ({len(expand['clauses'])} clauses)")
        for c in expand["clauses"]:
            t = S.normalise(c["text"])
            hits = [r for r in reqs if merge_key(r["source"]) == c["source"] and r["origin"] == "shadow"
                    and (t in S.normalise(r["text"]) or S.normalise(r["text"]) in t)]
            if not hits:
                n += 1
                r = requirement(S.make_id(module, "R", n), c["source"], c["text"],
                                EXPAND_VERIFY.get(c["status"], "assertion"),
                                f"expand_checkers status {c['status']}", "expand")
                reqs.append(r)
                hits = [r]
            for r in hits:
                r["aliases"].append(f"expand:{expand['folder']}:{c['id']}")
                if r["origin"] == "shadow" or len(hits) == 1:
                    r["verify_by"] = EXPAND_VERIFY.get(c["status"], r["verify_by"])
                    r["verify_by_basis"] = f"expand_checkers status {c['status']}"
                    r["kind"] = kind_of(r["source"], r["verify_by"])
                src = f"evidence/ai_runs/{expand['folder']}"
                for lb in c.get("existing", []) + c.get("added_asserts", []):
                    add_link(r, S.link(f"{sva}:{lb}", "assertion", "imported", src,
                                       note=f"{c['id']} {c['status']}" + (" (existing)" if lb in c.get("existing", []) else " (added)")))
                for lb in c.get("added_covers", []):
                    add_link(r, S.link(f"{sva}:{lb}", "cover", "imported", src, note=f"{c['id']} {c['status']} (added)"))
        for run in ev["expand"]:
            if run["unit"] != module or run is expand:
                continue
            for c in run["clauses"]:
                for r in reqs:
                    if merge_key(r["source"]) == c["source"] and S.normalise(r["text"]) == S.normalise(c["text"]):
                        r["aliases"].append(f"expand:{run['folder']}:{c['id']}")
    # derived requirements: the kept trace-mined properties now in the checker
    d, mined_from = 0, set()
    ck = ev["checkers"].get(module)
    if ck:
        mined = {}
        for run in ev["mine"]:
            if run["unit"] != module:
                continue
            for it in run["items"]:
                if it["name"] and it["id"] in run["kept"]:
                    mined[f"a_{it['name']}"] = (run, it)
        for g in ck["groups"]:
            if g["section"] != "trace_mined":
                continue
            hit = next(((lb, mined[lb]) for lb in g["asserts"] if lb in mined), None)
            if not hit:
                continue
            lb, (run, it) = hit
            d += 1
            mined_from.add(run["folder"])
            text = it["purpose"] or it["rule"]
            r = requirement(S.make_id(module, "D", d), f"mined:{run['folder']}:{it['id']}", text, "assertion",
                            f"mine_traces verdict {it['verdict']}, kept by its gate", "mined")
            r["kind"] = "derived"
            r["rationale"] = it["reason"]
            r["rule"] = it["rule"]
            r["aliases"].append(f"mined:{run['folder']}:{it['id']}")
            src = f"evidence/ai_runs/{run['folder']}"
            for a in g["asserts"]:
                add_link(r, S.link(f"{sva}:{a}", "assertion", "imported", src, note=f"{g['name']} ({g['tag']})"))
            for cv in g["covers"]:
                add_link(r, S.link(f"{sva}:{cv}", "cover", "imported", src, note=f"{g['name']} ({g['tag']})"))
            reqs.append(r)
    if mined_from:
        sources.append(f"{len(mined_from)} mine_traces runs ({d} kept properties)")
    for r in reqs:
        r["aliases"] = sorted(set(r["aliases"]), key=r["aliases"].index)
    table = {"schema": S.SCHEMA_VERSION, "module": module,
             "generated": NOTE.format(commit=commit, sources="; ".join(sources)),
             "contract_commit": commit, "next_id": {"R": n + 1, "D": d + 1}, "requirements": reqs}
    if module == "reg_file":
        table["letter_ids"] = letter_table(ev)
    return table


def letter_table(ev):

    """
    Purpose: reg_file's letter ids (contract A1 .. G1, F5, F6), kept as
             aliases with nothing to resolve to: each with where it is
             cited and the assertions and covers of the PAC group that cites
             it, so the designer can map it to a requirement by hand
             (resolves_to) or retire it.
    """
    ck = ev["checkers"].get("reg_file", {"groups": []})
    out = []
    for lid in sorted(ev["letters"], key=lambda x: (x[0], int(x[1:]))):
        labels = []
        for w in ev["letters"][lid]:
            g = next((g for g in ck["groups"] if g["name"] == w["what"]), None)
            if g and w["file"].startswith("sva/"):
                labels += [f"reg_file_sva:{lb}" for lb in g["asserts"] + g["covers"]]
            elif not w["file"].startswith("sva/") and w["what"]:
                labels.append(f"host_if:{w['what']}")
        out.append({"id": lid, "defined": False, "cited_by": ev["letters"][lid],
                    "labels": sorted(set(labels)), "resolves_to": []})
    return out


def system_seed_verify(st):

    """
    Purpose: (verify_by, waiver_candidate) of one README statement:
             informative for the introduction, the structure tables, the
             verification-status table and the plain lead-ins; static for
             the pin list and the timing constants; test (verified by the
             whole-supervisor suites) for the rest; a known issue or
             limitation is a waiver candidate.
    """
    h, form, text = st["heading"], st["form"], st["text"]
    if h == "" or (h == "Blocks" and not text.startswith("All timing derives")):
        return "none", None
    if h == "Why move it" and form == "sentence":
        return "none", None
    if h == "Still open":
        if text.startswith(("**Known issues", "**Known limitation")):
            return "test", "README known issue or limitation - a candidate waiver, not waived until the designer says"
        return "none", None
    if text.endswith(":") or text.startswith("One latch with two trip sources") or "implements the" in text:
        return "none", None
    if h == "Pins" and form == "row" or text.startswith("All timing derives"):
        return "static", None
    return "test", None


def seed_system(ev, commit, modules):

    """
    Purpose: The seeded system table (see the file description): the README
             statements, then the register-map rows that show another
             module's state, allocated to reg_file by the same quote.
    """
    reqs, n = [], 0
    for st in ev["readme"]:
        if st["heading"] in README_SKIP:
            continue
        v, waiver_candidate = system_seed_verify(st)
        n += 1
        r = requirement(S.make_id("SYS", "R", n), f"readme:{E.README_SECTION}/{st['heading'] or '(lead)'}",
                        st["text"], v, f"README {st['form']}", "readme")
        r["kind"] = "informative" if v == "none" else "system"
        r["allocated_to"] = []
        r["allocation_confirmed"] = False
        if waiver_candidate:
            r["waiver_candidate"] = waiver_candidate
        reqs.append(r)
    rf = modules.get("reg_file")
    ports = {p["name"] for p in ev["contracts"].get("reg_file", {}).get("ports", []) if p["direction"] == "input"}
    if rf:
        for req in rf["requirements"]:
            if not req["source"].startswith("regmap:"):
                continue
            named = set(re.findall(r"\b[a-z_][a-z0-9_]*\b", req["text"])) & ports
            if not named:
                continue
            n += 1
            r = requirement(S.make_id("SYS", "R", n), req["source"], req["text"], "test",
                            "register-map row that presents another module's state: " + ", ".join(sorted(named)),
                            "regmap")
            r["kind"] = "system"
            r["allocated_to"] = [req["id"]]
            r["allocation_confirmed"] = False
            r["allocation_note"] = ("reg_file by the same quote; the module that drives "
                                    + ", ".join(sorted(named)) + " is for the designer to add")
            req["parent"].append(r["id"])
            reqs.append(r)
    crs = [{"id": k, **v} for k, v in sorted(ev["crs"].items(), key=lambda kv: int(kv[0][1:]))]
    return {"schema": S.SCHEMA_VERSION, "module": "SYS",
            "generated": NOTE.format(commit=commit, sources=f"README.md section {E.README_SECTION} "
                                     f"({len(ev['readme'])} statements) and the reg_file register map"),
            "contract_commit": commit, "next_id": {"R": n + 1}, "requirements": reqs,
            "change_requests": crs}


def load_evidence():

    """Purpose: The evidence the seeding reads, once."""
    rd, _ = E.readme()
    return {"shadow": E.shadow_runs(), "expand": E.expand_runs(), "mine": E.mine_runs(),
            "checkers": E.checkers(), "letters": E.letter_ids(), "contracts": E.contracts(),
            "readme": rd, "crs": E.change_requests()}


def write(table, out, force):

    """Purpose: Write one table unless it exists (or force); return whether it was written."""
    name = "system" if table["module"] == "SYS" else table["module"]
    path = out / f"{name}.json"
    if path.exists() and not force:
        print(f"  {name:16s} exists - left alone")
        return False
    problems = S.validate(table, path.name)
    if problems:
        sys.exit("\n".join(problems))
    path.write_text(json.dumps(table, indent=1, ensure_ascii=False) + "\n")
    reqs = table["requirements"]
    links = sum(len(r["links"]) for r in reqs)
    print(f"  {name:16s} {len(reqs):4d} requirements ({sum(1 for r in reqs if '.D' in r['id'])} derived), "
          f"{links} imported links")
    return True


def main():

    """Purpose: Seed the tables asked for that do not exist yet."""
    ap = argparse.ArgumentParser(description="Seed the requirement tables (a first draft for review).")
    ap.add_argument("--modules", default="")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    if args.force and out.resolve() == OUT.resolve():
        sys.exit("--force is refused for requirements/: a table there is the designer's once seeded")
    out.mkdir(parents=True, exist_ok=True)
    ev = load_evidence()
    commit = E.head()
    units = sorted({r["unit"] for r in ev["shadow"] + ev["expand"] if r["unit"]})
    wanted = [m for m in args.modules.split(",") if m] or units + ["SYS"]
    tables = {}
    for m in units:
        t = seed_module(m, ev, commit)
        if t:
            tables[m] = t
    # always built: it also sets the parent of the reg_file requirements it is allocated to
    tables["SYS"] = seed_system(ev, commit, tables)
    for m in wanted:
        if m not in tables:
            print(f"  {m:16s} has no clause table - nothing to seed")
            continue
        write(tables[m], out, args.force)


if __name__ == "__main__":
    main()
