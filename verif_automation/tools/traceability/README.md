# tools/traceability - the requirements traceability matrix

Which requirement does each check verify, which test exercises it, which faults it catches - and
what is left with no evidence at all. No AI, no simulation: the matrix is built from tables of
requirements kept in `verif_automation/requirements/` and from records that already exist (the
contracts at HEAD, the checkers in `sva/`, the mutation records, the newest regression results,
the AI-run records in `evidence/ai_runs/`). The same inputs always give the same bytes.

## What it traces

```
SYS.R<n>  (README: whole-supervisor behaviour)
   | allocated_to / parent
<module>.R<n>  (a verbatim contract quote)      <module>.D<n>  (derived: a mined property)
   | link: assertion / cover / test / bin / shadow / static
PAC group in sva/<group>/<module>_sva.sv - its assertion(s) and paired cover(s)
   |-- cover hits per regression build  ->  the testbench that hit them (exercised)
   |-- killed_by in evidence/mutation/<module>.json  ->  mutants caught, unique kills,
   |                                                     cocotb tests credited through kills
   '-- gap-closure groups that name the assertion  ->  live survivors held against it
```

Backward, every assertion, cover, test, coverage bin and live surviving mutant is listed with the
requirements it traces to - or as an orphan.

| Command | What it does |
|---|---|
| `make trace_seed` | seed `requirements/<module>.json` and `requirements/system.json` from the clause tables of the shadow-model and expand_checkers runs, the kept trace-mined properties and the README - a first draft for review. A table that exists is never overwritten (`MODULE=` for some) |
| `make trace_matrix` | build the matrix in `build/trace_matrix/` (not committed); prints the headline numbers |
| `make trace_check` | the self-check (below); fails on any error. `STRICT=1` fails on warnings too, `FAST=1` skips the two-build comparison |
| `make trace_matrix RECORD=1` | build, run the self-check on the build, and keep it in `evidence/traceability/<date>_matrix/` with a row in `evidence/traceability/ledger.md`. Refused while a tracked input has uncommitted changes or the self-check fails. Only an explicit `RECORD=1` records: the Makefile's default `RECORD=1` is for the mutation steps |

The output: `index.md` (per-module headline numbers, the gap totals, the inputs' standing, the
known limits), `<module>.md` (forward table, per-requirement detail, backward table, live
survivors), `gaps.md` (every gap with its ids), `suggestions.md` (inferred links, never counted),
`matrix.csv` (one row per requirement-evidence edge) and `matrix.json` (the whole resolved graph,
with the hash, size and modification time of every input, and the commit).

Cover hits are read from the newest regression builds under `$TBBUILD` (`~/build/sync_buck`,
outside the repository, as `sim/` writes them). Refresh them with the normal `sim/` targets - `make
-C ../sim tb_<module>`, `tb_host_if`, `tb_top_cocotb` - before building a matrix to record.

## Requirement ids

| Id | What | Source of the quote |
|---|---|---|
| `<module>.R<nnn>` | a contract requirement | `description`, `port:<name>`, `param:<name>`, or `regmap:<address>` (a register-map row of reg_file's description) |
| `<module>.D<nnn>` | a derived requirement: a promise the design makes that the contract does not state - one per kept trace-mined property, with the mined rule and why it was judged intended | `mined:<run>:<candidate>` |
| `SYS.R<nnn>` | a system requirement, from the README's Digital Supervisor section | `readme:<heading>` |

The number is handed out once, from the table's `next_id`, and **never again**: a requirement
that is not one is retired (`status: retired`, with `retired_why`), never deleted, so its id is
never taken by another. A new quote takes a new id; the old one is retired. The self-check holds
every table against every committed version of itself to enforce this.

Each requirement keeps its quote verbatim and its `fingerprint`, the sha1 of the quote with
whitespace runs made one space. At every build the quote is looked for at its source at HEAD - the
contract is extracted in memory, never from an older `build/contract/` - and a requirement whose
quote is gone is **stale** (gap 8). The id stays; the designer retires it or re-quotes it under a
new id.

`aliases` names every per-run clause id that means the same clause (`shadow:<run>:C<n>`,
`expand:<run>:C<n>`), so a C-id cited in any AI record resolves to one stable id. The reg_file
letter ids (`contract A1`, `B1-B3` ... `G1`, `F5`, `F6`) that the handwritten reg_file checker and
two host_if tests cite are defined nowhere in the tree or its history; `reg_file.json` keeps them
under `letter_ids` with where they are cited and the labels they sit beside, and they stay in gap 9
until the designer writes `resolves_to`.

Other fields: `kind` (functional, interface, parameter, register, timing, static, informative,
derived, system), `verify_by` (assertion, test, scoreboard - these call for dynamic evidence;
static, cross_module, untestable, none - these do not), `verify_by_basis` (why the seeding chose
it), `status` (active, retired, waived with `waiver`), `parent` (SYS ids), and for SYS
`allocated_to` and `allocation_confirmed`. `schema.py` describes the form in full.

## Links: confirmed, imported, inferred

A link is stored in the requirement's `links`: `to` (the evidence id), `kind`, `how`, `from`,
`confirmed`.

| Link | What it is | Counted |
|---|---|---|
| **confirmed** | a stored link with `confirmed: true` - the designer has read the check against the quote and agrees it verifies it. `how: explicit` when the designer wrote it, `how: imported` when it was read from a record and then confirmed | in the **headline** numbers |
| **imported** | a stored link read by the seeding from a record whose gate passed - an expand_checkers clause table (`existing`, `added_asserts`, `added_covers`), a shadow-model run that modelled the clause, a kept trace-mined property - with `from` naming the record, and `confirmed: false` | beside the headline, in brackets, marked unconfirmed |
| **inferred** | a suggestion only, never stored: for a PAC group that traces to no requirement, the requirements of its module whose quote shares the most words with the group's Purpose text | never - `suggestions.md` |

Evidence ids: an assertion or cover is `<module>_sva:<label>` (labels repeat across checkers); a
test is `tb:<top>` for a unit or integration testbench, `<suite>:<function>` for a cocotb test
(`host_if`, `pmic_top_cocotb`) or `suite:<suite>` for a whole suite; a coverage bin is its path
(`host_if.threshold.reason[accepted]`); a shadow model is its run folder; a static link is free text
naming the lint rule or elaboration check.

From the stored links the resolver derives, per trust level:

- **paired covers** - every cover in the PAC group of a linked assertion, with its hits in every
  regression build;
- **exercised by** - the testbenches whose run hit a paired cover (a cocotb suite as a whole: its
  regression is one run);
- **kills** - the mutants a linked assertion caught, from the records' `killed_by` (every
  assertion that failed, not only the first); **unique kills** are the ones no other
  requirement's assertions caught;
- **tests through kills** - the cocotb tests that failed on a mutant a linked assertion also
  caught;
- **live survivors** - survivors not decided equivalent (undecided, gap or accepted) of a
  gap-closure group whose closing checks include a linked assertion;
- **score** - kills / (kills + live survivors): kill-attributed, see the limits.

A mutation record names bare labels; one is read as the mutated module's own checker's when that
checker has it, else as the one checker that has it, else as every checker that has it (counted as
ambiguous in `index.md`).

## Reading the numbers

Every number is given twice: **confirmed links only** (the headline), then **in brackets** with the
imported, unconfirmed links counted too. Percentages are over the requirements whose `verify_by`
calls for dynamic evidence; informative, static, cross-module and untestable ones are counted
apart. While no link is confirmed, every headline gap holds every requirement - that is the true
state of a seeded draft, not a fault of the tool.

## The gaps

Each is a section of `gaps.md`, with every id.

| # | Gap | How to read it, and what closes it |
|---|---|---|
| 1 | requirements calling for evidence with no assertion, cover or test | nothing verifies the promise. Link the check that does, or write one, or change `verify_by` with a reason |
| 2 | requirements whose only links are imported | the evidence exists but nobody has confirmed it checks this quote. Read it and set `confirmed: true`, or drop the link |
| 3 | non-vacuity: assertions whose PAC group has no cover; assertions whose paired covers never hit; covers at zero; covers no build reports | an assertion whose antecedent never fires passes without checking anything. A missing cover is a checker to extend; a cover at zero is stimulus to add; "no build reports" is a regression to run |
| 4 | requirements whose linked assertions killed no mutant | the check discriminates nothing the mutants tried - the mutants miss this behaviour, or the assertion is too weak. Look at the RTL lines it guards |
| 5 | requirements no test exercises: no paired cover hit in any build read, no test linked | verified only on paper. Stimulus to add, or a cover to add to the group |
| 6 | orphans: assertions, covers, tests, coverage bins tracing to no requirement, split by where the check came from (handwritten, gap closure, contract-extracted, trace-mined) | a check with no stated reason. Link it to the requirement it checks, write the missing (derived) requirement, or question the check |
| 7 | live survivors mapped to no requirement | a fault no check catches that no requirement owns: the gap-closure group that holds it names no check linked to a requirement. Its absence from every score is the reason to read scores with this section |
| 8 | stale: requirements whose quote is gone from its source at HEAD; inputs older than what they describe (the contract extraction, shadow-model, expand_checkers and mutation runs on RTL or a checker changed since, a cover file older than its checker or RTL, a module whose covers no build reports, a table seeded from a contract changed since); contract text at HEAD that no requirement quotes | a stale quote is retired or re-quoted under a new id; a stale input is a step to rerun; unquoted contract text needs a requirement or a reason it is not one. The matrix builds with every stale row flagged, never refuses |
| 9 | dangling links (the target does not exist); labels cited in records that no checker has now; ids cited but defined nowhere (the reg_file letter ids) | a dangling link is an error in a table (the self-check fails); cited labels are history to know about; undefined ids wait for `resolves_to` |
| 10 | static or untestable requirements with no static link and no `reason` | say why it needs no simulation, and how it is checked |
| 11 | waived requirements, waiver candidates (the README's known issues), the RTL change requests R1-R6 | the designer's decisions to make; nothing is waived by the seeding |
| 12 | SYS requirements with no allocated module requirement, allocated but unconfirmed; module requirements with no parent (informational) | top-down decomposition still to review |

## Confirming a link, and other edits

The tables are the designer's to edit by hand; the tool never rewrites one that exists.

1. Open `requirements/<module>.json` and the module's page in `build/trace_matrix/<module>.md`.
2. For an imported link: read the PAC group (`sva/.../<module>_sva.sv`, the label in `to`) against
   the quote in `text`. If it checks that promise, set `"confirmed": true`; if not, delete the link
   (a link is evidence, not an id - removing one is fine).
3. To add a link, append
   `{"to": "<module>_sva:<label>", "kind": "assertion", "how": "explicit", "from": "", "confirmed": true}`
   (a cover, test, bin or static link the same way, with its own `kind` and id form above).
4. A requirement that is not one: `"status": "retired"` with `"retired_why"`. A new one: the id from
   `next_id`, then raise `next_id`; the quote verbatim from its source, and
   `"fingerprint"` = `python3 -c 'import sys; sys.path.insert(0, "tools/traceability"); import schema;
   print(schema.fingerprint(open(0).read()))' <<< "the quote"`.
5. A static or untestable requirement: add `"reason"`, and a `static` link where a lint rule or an
   elaboration check is the evidence. A waiver: `"status": "waived"` with `"waiver"`.
6. SYS allocation: the module ids in the SYS requirement's `allocated_to`, the SYS id in each one's
   `parent` (the self-check holds the two sides equal), then `"allocation_confirmed": true`.
7. `make trace_check`, `make trace_matrix`, read the numbers, commit the table (one module per
   commit), and `make trace_matrix RECORD=1` at a milestone.

## The self-check (`make trace_check`)

`trace_check.py`, exit 1 on any error:

- **schema** - every table well formed (`schema.validate`): fields, values, id form and module,
  numbers below `next_id`, fingerprints matching their quotes, link kinds.
- **ids** - unique across the tables; never reused: every id any committed version of a table held
  is still there with the same fingerprint, and `next_id` never went down.
- **links** - every link target exists; `parent` and `allocated_to` agree both ways.
- **inputs** - every requirement table, mutation record, checker and cover file was read and
  hashed. Stale inputs and stale quotes are **warnings** (errors with `STRICT=1`), and so is a
  `build/trace_matrix/` built from other inputs than the present ones.
- **kills** - per module, the killed count the matrix reads equals `record.py`'s and the `all` row
  of `evidence/mutation/<module>.md`; every killed mutant is attributed to an assertion, killed by
  tests or checks alone, or named only by labels no checker has now; no requirement is credited a
  mutant that is not killed.
- **labels** - the labels the matrix knows equal a fresh parse of every checker with the shared
  tokeniser (`tools/common/svparse.py`), a different path from the matrix's own reader; assertion
  labels start `a_`, cover labels `c_`.
- **determinism** - two builds, in separate processes with different hash seeds, are
  byte-identical.
- **fixtures** - `fixtures/fx_counter.sv`, its checker, its table and its evidence (in the readers'
  output form), whose gaps are known in advance: no assertion, imported-only link, assertion with no
  cover, cover never hit, killed no mutant, untested, orphan assertion, unmapped live survivor,
  stale quote. Each perturbation of the clean requirement - drop its link, zero its cover, drop its
  kill, edit its quote, unconfirm its link, point it at a missing label - must move it into its gap,
  and a repeated id, an id at `next_id`, a wrong fingerprint, a deleted id, a reused id and a
  falling `next_id` must be refused. The fixture files sit under `tools/`, outside the linted and
  simulated trees.

## Known limits

- **No formal verification.** No property in this flow is proved: there is no SymbiYosys or other
  formal run anywhere in the repository. Every assertion is checked only on the clocks a simulation
  reached, so an assertion that never failed holds on those runs, not in general. The formal column
  is kept, empty.
- **cocotb tests are credited at suite level and through kills.** A cocotb suite's regression is one
  run with one cover file, so cover hits credit the suite, not a test. A single test is credited to
  a requirement only when it failed on a mutant that one of the requirement's assertions also
  caught. No test was rerun alone for per-test cover attribution.
- **Per-requirement mutation scores are kill-attributed.** A requirement's mutants are the ones its
  assertions caught plus the live survivors of gap groups its assertions close - not an
  independently sampled fault set per requirement. A mutant caught by several requirements'
  assertions counts for each; a live survivor no requirement owns (gap 7) counts against none, so a
  score reads 100% wherever none is mapped.
- **Imported links are unconfirmed**, and the requirement tables are a seeded first draft: the
  boundaries come from the shadow-model clause segmentation and have not been reviewed.
- **The trust in an imported link is the trust in its record's gate.** expand_checkers and
  mine_traces gates check that a property is legal, passes on the real RTL and its cover hits - not
  that it checks the quote it was filed under.
- **Cover hits are those of the newest regression builds on the machine that built the matrix**
  (`$TBBUILD`), which may be older than the checker; each such build is listed as a stale input,
  and a recorded matrix hashes every cover file it read.
- **Functional coverage bins** are read from each cocotb suite's committed soak XML; no bin is linked
  to a requirement yet.
- **System requirements** come from the README's prose, so their boundaries are a reading of it, and
  the analog specification enters only through the package constants derived from it.

## Files

| File | What |
|---|---|
| `schema.py` | the table form and its validation; `schema.py FILE...` checks tables by hand |
| `evidence.py` | the readers, one per kind of record, each noting every file it reads with its hash; `evidence.py` alone prints what each found |
| `seed.py` | the seeding of the first draft |
| `resolve.py` | the link resolver: per requirement and trust level, everything above; stale inputs; unquoted contract text; suggestions |
| `trace_matrix.py` | the writers, and `--record` |
| `trace_check.py` | the self-check |
| `fixtures/` | the fake module of the self-check |
