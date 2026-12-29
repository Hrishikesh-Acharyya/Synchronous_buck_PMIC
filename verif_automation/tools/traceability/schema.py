#!/usr/bin/env python3
#
# Filename:         schema.py
#
# File Description: The form of a requirement table - one JSON file per
#                   module in verif_automation/requirements/, and one for the
#                   system (SYS) requirements - and the checks every table
#                   must pass before the matrix is built from it.
#
#                   A table holds:
#                     schema         the form's version (SCHEMA_VERSION)
#                     module         the module, or "SYS" for system.json
#                     generated      who or what wrote the table, and that a
#                                    seeded table is a first draft for the
#                                    designer's review
#                     contract_commit  the commit of the contract the quotes
#                                    were taken from
#                     next_id        the next free number per prefix (R, D):
#                                    a number is handed out once and never
#                                    again, so a retired requirement keeps
#                                    its id and no later one takes it
#                     requirements   the requirements, below
#                     letter_ids     reg_file only: ids that the checker and
#                                    the tests cite but nothing defines
#
#                   A requirement holds:
#                     id           <module>.R<nnn> (from the contract),
#                                  <module>.D<nnn> (derived: a promise the
#                                  design makes that the contract does not
#                                  state) or SYS.R<nnn> (system)
#                     source       where the quote is: description,
#                                  port:<name>, param:<name>,
#                                  regmap:<address> (a register-map row of
#                                  the description), readme:<heading>,
#                                  mined:<run>:<candidate> (derived)
#                     text         the quote, verbatim
#                     fingerprint  sha1 of the whitespace-normalised quote;
#                                  a quote no longer found at its source
#                                  marks the requirement stale
#                     kind, verify_by, status - from the KINDS, VERIFY_BY
#                                  and STATUSES below
#                     aliases      every per-run id that names the same
#                                  clause: shadow:<run>:<Cn>,
#                                  expand:<run>:<Cn>, reg_file_letter:<id>
#                     parent       SYS ids this requirement is allocated from
#                     allocated_to SYS only: the module requirements it is
#                                  decomposed into
#                     waiver       null, or the text and reference that
#                                  waive it (status waived)
#                     links        the evidence named for it, below
#
#                   Optional fields a seeded requirement also carries:
#                     origin           shadow, expand, mined, readme, regmap -
#                                      the table it was seeded from
#                     verify_by_basis  why the seeding chose its verify_by
#                     rationale, rule  derived only: why the mined property
#                                      was judged intended, and the rule
#                     allocation_confirmed, allocation_note  SYS only: the
#                                      allocation is a draft until confirmed
#                     waiver_candidate  a README known issue: a waiver the
#                                      designer may grant (status waived)
#                     retired_why      the reason, once status is retired
#                   Quotes are verbatim up to whitespace: a clause table
#                   keeps a contract's words but joins its lines, so every
#                   comparison is on the normalised text.
#                   system.json also lists the RTL change requests
#                   (change_requests), the waiver candidates of
#                   evidence/rtl_change_requests.md.
#
#                   A link holds:
#                     to         the evidence id: <checker>:<label> for an
#                                assertion or cover, <suite>:<test> for a
#                                test, the bin path for a coverage bin, the
#                                run folder for a shadow model
#                     kind       one of LINK_KINDS
#                     how        explicit (written by the designer) or
#                                imported (read from a gated AI record);
#                                inferred links are never stored here - they
#                                are suggestions in the matrix output only
#                     from       the record an imported link was read from
#                     confirmed  true once the designer has checked it; only
#                                confirmed links count in the headline
#                                numbers
#
#                   Usage: imported by the seeding script and the matrix
#                   builder; `schema.py FILE...` checks tables by hand.
#
# Global variables: SCHEMA_VERSION, KINDS, VERIFY_BY, STATUSES, LINK_KINDS,
#                   HOWS, ID_RX - see below

import hashlib
import json
import re
import sys

# SCHEMA_VERSION: the version of the table form this file describes
SCHEMA_VERSION = 1
# KINDS: what a requirement is about
KINDS = ("functional", "interface", "parameter", "register", "timing", "static", "informative", "derived",
         "system")
# VERIFY_BY: how a requirement is meant to be verified. none is for an
#            informative statement (a title, a rationale) that promises
#            nothing to check
VERIFY_BY = ("assertion", "test", "scoreboard", "static", "cross_module", "untestable", "none")
# STATUSES: a requirement's standing; a retired one stays in the table with
#           its reason, so its id is never handed out again
STATUSES = ("active", "retired", "waived")
# LINK_KINDS: the kinds of evidence a requirement can be linked to
LINK_KINDS = ("assertion", "cover", "test", "bin", "shadow", "static")
# HOWS: how a stored link was found
HOWS = ("explicit", "imported")
# ID_RX: a requirement id - <module>.R<nnn>, <module>.D<nnn> or SYS.R<nnn>
ID_RX = re.compile(r"^(?P<module>[A-Za-z_][A-Za-z0-9_]*)\.(?P<prefix>[RD])(?P<n>\d{3,})$")


def normalise(text):

    """
    Purpose: The text with every run of whitespace made one space and the
             ends trimmed - the form quotes are compared and hashed in, since
             a contract keeps its line breaks and a clause table does not.
    """
    return " ".join((text or "").split())


def fingerprint(text):

    """Purpose: sha1 of the whitespace-normalised text, as hex."""
    return hashlib.sha1(normalise(text).encode()).hexdigest()


def make_id(module, prefix, n):

    """Purpose: A requirement id from its parts: make_id('pgood_gen', 'R', 4) is pgood_gen.R004."""
    return f"{module}.{prefix}{n:03d}"


def link(to, kind, how, source, confirmed=False, note=""):

    """Purpose: One link record in the stored form."""
    rec = {"to": to, "kind": kind, "how": how, "from": source, "confirmed": bool(confirmed)}
    if note:
        rec["note"] = note
    return rec


def validate(table, path="table"):

    """
    Purpose: Every problem with one table's form, as messages naming the
             requirement: fields missing or of the wrong value, ids that are
             malformed, belong to another module, repeat, or lie at or above
             next_id (a number not yet handed out), fingerprints that do not
             match their text, links of an unknown kind. An empty list means
             the table is well formed; whether its links resolve and its
             quotes are still current is the matrix builder's check.
    """
    out = []
    if table.get("schema") != SCHEMA_VERSION:
        out.append(f"{path}: schema {table.get('schema')!r}, expected {SCHEMA_VERSION}")
    module = table.get("module")
    if not module:
        out.append(f"{path}: no module")
    if not table.get("generated"):
        out.append(f"{path}: no generated note")
    nxt = table.get("next_id") or {}
    seen = set()
    for r in table.get("requirements", []):
        rid = r.get("id", "?")
        where = f"{path}: {rid}"
        m = ID_RX.match(rid)
        if not m:
            out.append(f"{where}: malformed id")
        else:
            if m.group("module") != module:
                out.append(f"{where}: id belongs to {m.group('module')}, table is {module}")
            if int(m.group("n")) >= int(nxt.get(m.group("prefix"), 0)):
                out.append(f"{where}: number not below next_id[{m.group('prefix')}] = {nxt.get(m.group('prefix'))}")
            if module == "SYS" and m.group("prefix") != "R":
                out.append(f"{where}: system requirements are SYS.R<nnn>")
        if rid in seen:
            out.append(f"{where}: id used twice")
        seen.add(rid)
        for f in ("source", "text", "fingerprint", "kind", "verify_by", "status", "aliases", "parent", "links"):
            if f not in r:
                out.append(f"{where}: no {f}")
        if r.get("kind") not in KINDS:
            out.append(f"{where}: kind {r.get('kind')!r} is not one of {', '.join(KINDS)}")
        if r.get("verify_by") not in VERIFY_BY:
            out.append(f"{where}: verify_by {r.get('verify_by')!r} is not one of {', '.join(VERIFY_BY)}")
        if r.get("status") not in STATUSES:
            out.append(f"{where}: status {r.get('status')!r} is not one of {', '.join(STATUSES)}")
        if r.get("status") == "waived" and not r.get("waiver"):
            out.append(f"{where}: waived with no waiver text")
        if r.get("status") == "retired" and not r.get("retired_why"):
            out.append(f"{where}: retired with no reason (retired_why)")
        if "text" in r and r.get("fingerprint") != fingerprint(r["text"]):
            out.append(f"{where}: fingerprint does not match the text")
        for p in r.get("parent", []):
            if not (ID_RX.match(p) and p.startswith("SYS.")):
                out.append(f"{where}: parent {p} is not a SYS id")
        for a in r.get("allocated_to", []):
            if not ID_RX.match(a) or a.startswith("SYS."):
                out.append(f"{where}: allocated_to {a} is not a module requirement id")
        for ln in r.get("links", []):
            if ln.get("kind") not in LINK_KINDS:
                out.append(f"{where}: link to {ln.get('to')} has kind {ln.get('kind')!r}")
            if ln.get("how") not in HOWS:
                out.append(f"{where}: link to {ln.get('to')} has how {ln.get('how')!r} (inferred links are not stored)")
            if not ln.get("to"):
                out.append(f"{where}: a link with no target")
            if ln.get("how") == "imported" and not ln.get("from"):
                out.append(f"{where}: imported link to {ln.get('to')} names no record it came from")
    return out


def main():

    """Purpose: Check the tables named on the command line; exit 1 on any problem."""
    bad = 0
    for path in sys.argv[1:]:
        problems = validate(json.load(open(path)), path)
        for p in problems:
            print(p)
        bad += len(problems)
    print(f"{len(sys.argv) - 1} tables, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
