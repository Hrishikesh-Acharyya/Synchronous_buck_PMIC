# verif_automation

Verification beyond the handwritten suites in `tb/` and `sva/`: tools that
check or extend that work, an agent that writes more of it under
deterministic gates, and the dated record of what both found.

The handwritten testbenches and bound checkers stay where they are and stay
the reference. Everything here either measures them (lint, mutation testing,
the traceability matrix), tests the RTL against an independent reading of its
contract (shadow models), or adds checks to them that a gate has already run
on the real RTL (gap closure, contract-extracted and trace-mined checkers).
Nothing here edits RTL.

| Folder | What it holds |
|---|---|
| [`tools/`](tools/README.md) | deterministic tools, no agent: fixed rules, run from `make`, the same answer every time. Lint, the shared SystemVerilog reader, the contract extractor, the mutation runner, the shadow-model harness, trace mining and the traceability matrix |
| [`ai/`](ai/README.md) | the agent steps: the task given for each (`ai/tasks/`), the scripts that run it and gate its answer (`ai/scripts/`), and the rules it works under - read-only, never the RTL, writes only in scratch |
| [`requirements/`](requirements/) | the requirement tables the traceability matrix is built from, one per module plus `system.json` |
| [`evidence/`](evidence/README.md) | every kept result, named `<date>_<what>`: lint reports, the per-module mutation records, every agent run and its ledger, the recorded traceability matrices, RTL change requests |

Each folder has its own README, and so does each tool. Commands for this
folder are in its own `Makefile` (`make help`), kept apart from
`sim/Makefile`, which runs the verification suites. Generated output goes to
`build/`, which is not committed; anything kept as a record is copied into
`evidence/`. Nothing in this folder is part of CI.

## Contents

- [The flow](#the-flow)
- [Ground rules for the agent steps](#ground-rules-for-the-agent-steps)
- [1. Contract extraction](#1-contract-extraction)
- [2. Shadow model](#2-shadow-model)
- [3. Checker expansion from the contract](#3-checker-expansion-from-the-contract)
- [4. Trace mining and trace-mined checkers](#4-trace-mining-and-trace-mined-checkers)
- [5. Mutation testing](#5-mutation-testing)
- [6. Gap creation and closure, with mutant killing](#6-gap-creation-and-closure-with-mutant-killing)
- [7. Traceability matrix](#7-traceability-matrix)
- [8. Lint rules](#8-lint-rules)
- [Current results](#current-results)
- [Known limits](#known-limits)
- [Running it](#running-it)

## The flow

```
           RTL (rtl-systemverilog/)                handwritten tb/ and sva/
                      |                                       |
 make contract  ->  contract: header, parameters, ports - never the body
                      |
      +---------------+------------------+---------------------------+
      |                                  |                           |
 make shadow                        make expand                 make mine
 a model from the contract;         the clauses the checker     traces of passing runs ->
 the harness runs it beside         misses; the gate runs       candidates and anomalies;
 the RTL on every clock             them on the real RTL        make mine_traces judges them
      |                                  |                           |
 divergences -> change requests     CONTRACT-EXTRACTED          TRACE-MINED section
      |                             section                          |
      |                                  +-------------+-------------+
      |                                                |
      |      make ai_mutants -> make mutate (one-pass, or TWO_PASS=1 FIRST_FAIL=1)
      |               -> make judge -> make decide AS=equivalent|accepted|gap
      |                                                |
      |                 make close_gaps -> close_mutate -> close_promote
      |                 -> make mutate IDS=... (killed on the real tree)
      |                                                |
      +-------------------->  make trace_matrix  <-----+   requirement -> check -> test -> kills

 make lint (25 rules, P4 / P5 reset guards) runs in every gate that writes a checker
```

Each step reads what the steps before it recorded, never their scratch
output: a shadow model, an expansion or a trace-mined judgement refuses a
contract not extracted at HEAD; mutation runs the checkers as committed; gap
closure reads the designer's `gap` decisions from the mutation records; the
traceability matrix reads all of it from `evidence/`, `requirements/`, `sva/`
and the newest regression builds. The order of the numbered sections is the
order in which a module goes through them.

## Ground rules for the agent steps

The agent steps are the tasks in `ai/tasks/`, each started by its script in
`ai/scripts/` as a non-interactive `claude -p` call with the tools and paths
the task allows. In full in [`ai/README.md`](ai/README.md); in short:

1. **It never edits RTL.** `rtl-systemverilog/` and `rtl-verilog/` are
   read-only to it, enforced by the run's permission settings, and every gate
   checks that the repository did not change during the run. A suspected
   design bug becomes a row in
   [`evidence/rtl_change_requests.md`](evidence/rtl_change_requests.md) for
   the designer.
2. **It writes only in scratch** (`build/<step>/`), only the paths its task
   names. Moving anything into `sva/` or `tb/` is a separate `*_promote`
   command the designer runs after reading it.
3. **The simulator is the judge.** Nothing is accepted on the agent's word: a
   property must pass lint, pass on the real RTL with its cover hit, and,
   for a gap, kill its mutant.
4. **Independence where it matters.** A model or checker written from the
   contract never sees the RTL body; an agent judging the design (writing or
   judging mutants) never sees the testbenches or checkers.
5. **Everything is kept.** Every run, rejected or not, goes to
   `evidence/ai_runs/<date>_<task>/` - the command, the settings file, every
   prompt, every raw answer, every gate result - with one row in
   [`evidence/ai_runs/ledger.md`](evidence/ai_runs/ledger.md).

`make ai_check` checks that the agent is installed, answers in the tasks'
form, can read the RTL and cannot read the testbenches. `MODEL=` and
`EFFORT=` set the model and reasoning effort for every agent step (default
`sonnet`, `medium`); the model each run really used is read from its answers
into the record. `DRY=1` writes the prompts and the command and calls
nothing. `RECORD=0` leaves a run out of the records, for trying the tools.

## 1. Contract extraction

What a module promises at its boundary, in a form a tool or an agent task
can read: the file header (File Description, Global variables), the
parameters and the ports with their descriptions - **never the body**. A
checker or model written from it therefore cannot copy the design's own
mistakes. A port or parameter with no description is listed as a gap: part
of the contract nobody wrote down. Details:
[`tools/contract/README.md`](tools/contract/README.md).

| Command | Inputs | Output | Evidence |
|---|---|---|---|
| `make contract` | the RTL headers, parameters and ports | `build/contract/<unit>.json` and `.md`, and `index.md` with the gaps, each stamped with its date and commit | the contract a step used is kept as `contract.json` in its run folder (shadow_model, expand_checkers, mine_traces) |

Feeds steps 2, 3 and 4, each of which refuses a contract not extracted at
HEAD, and step 7, which extracts again in memory at every build to look for
each requirement's quote.

## 2. Shadow model

A checker and a model written by the same hand from the same reading share
its mistakes. Here the agent writes a **shadow model** of one module - a
Python class that predicts every output on every clock - from the contract
alone, the package constants, the model API
([`tools/shadow/API.md`](tools/shadow/API.md)) and the unit's interface as
built. It never sees the RTL, the checker or the testbench. The differential
harness ([`tools/shadow/`](tools/shadow/README.md)) runs it beside the real
RTL with seeded constrained-random stimulus shaped by the designer's profile
(`tools/shadow/profiles/<unit>.json`), and reports every clock they disagree
on, grouped into divergence classes.

The gate: only the model file was written; it is plain computation (no file
I/O, process or `eval`; `tools/shadow/model_check.py`); it builds and steps
in an isolated interpreter; every clause it cites is quoted from the
contract; every seed ran; and every divergence class is explained - a
`design_bug` or a `contract_ambiguity` quoting the contract, or a
`model_error` that is gone on the next run. Up to four requests in all. A
`design_bug` or `contract_ambiguity` is a candidate change request for the
designer; the RTL stays the specification. There is no promote step: the
model is evidence. Rules:
[`ai/tasks/shadow_model/RULES.md`](ai/tasks/shadow_model/RULES.md).

| Command | Inputs | Output | Evidence |
|---|---|---|---|
| `make shadow MODULE=<m>` (`SEEDS=`, `CYCLES=`) | the contract at HEAD, the profile, the interface | `build/shadow_model/<run>/`: the model, the divergences, the summary | `evidence/ai_runs/<date>_shadow_model*/` (`summary.md`, `divergences.md`, the model, `profile.json`, `settings.json`) with a ledger row |
| `make shadow_show`, `make shadow_recheck` (no agent), `make shadow_load FROM=<folder>` | a scratch or kept run | the clause table, the divergence classes and verdicts | - |

Feeds step 4, which mines the shadow harness's stimulus beside each module's
testbench, and step 7, where a clause the model covered counts as
shadow-modelled.

## 3. Checker expansion from the contract

Mutation testing asks what the checkers miss for the faults it tries; this
asks, with no mutants, whether each checker checks what its module promises.
The agent is given the contract, that module's checker, its testbench and the
shared helpers - never the RTL - lists the contract's clauses, names the
existing assertions that check each one, and adds the missing ones as PAC
groups (property, assertion, cover on its antecedent) in a
`Section: CONTRACT-EXTRACTED CHECKERS` below every existing group. A clause
it cannot check from there is reported with its reason (`needs_stimulus`,
`needs_dut_port`, `scoreboard`, `cross_module`, `static`, `untestable`), not
forced.

The gate measures label by label against a run with the unchanged checker:
only allowed paths written; every earlier label still there; the answer
matches the file; `make lint` clean; the testbench passes on the real RTL
with verdict PASS; every new cover hit, no cover lost, and the armed
assertions rise by exactly the number added. Rules:
[`ai/tasks/expand_checkers/RULES.md`](ai/tasks/expand_checkers/RULES.md).

| Command | Inputs | Output | Evidence |
|---|---|---|---|
| `make expand MODULE=<m>` | the contract at HEAD, the checker, the testbench, `sva_pkg.sv`, `template_sva.sv` | `build/checker_expansion/<run>/out/sva/<checker>` | `evidence/ai_runs/<date>_expand_checkers*/` with a ledger row |
| `make expand_show`, `make expand_recheck` (no agent), `make expand_load FROM=` | a scratch or kept run | the clause table, the new covers' hits, the diff | - |
| `make expand_promote MODULE=<m>` (`APPROVE_EDITS=1` if an existing line changed) | the scratch checker | the section copied into `sva/` | the commit |

Feeds step 5 (new assertions to kill mutants with) and step 7: its clause
tables are among what the first requirement tables were seeded from.

## 4. Trace mining and trace-mined checkers

**Mining, no agent** ([`tools/trace_mining/README.md`](tools/trace_mining/README.md)).
`make mine` records every signal of a module at every clock of its passing
runs - its own testbench, and the shadow harness's stimulus where it has a
profile, captured in rounds of more seeds and longer runs until a round
reaches nothing new - and lists **candidate invariants** (rules from a fixed
set of templates that no sampled clock broke, with their support) and
**anomalies** (rules that held on a large support but broke a few times,
each break with a window of the signals around it). `reg_file` and
`spi_slave` are also captured from the host-interface cocotb suite
(`tb_host_if`), and `pmic_top` from the whole-supervisor suite
(`tb_top_cocotb`). Candidates the checker's assertions already imply are
proved so by logic (`tools/trace_mining/implied.py`) and listed apart, as
are those that most likely say only how the stimulus is paced. `quality.md`
says what the traces reached and what they cannot speak about. A candidate
is not a fact: a rule the stimulus never broke may be a property of the
stimulus.

**Judging, the agent** ([`ai/tasks/mine_traces/RULES.md`](ai/tasks/mine_traces/RULES.md)).
`make mine_traces` gives the agent the candidates and anomalies, the quality
report, the contract, the checker, the testbench and a read-only copy of the
RTL. Every candidate gets one verdict - `intended`, `already_checked`,
`coincidence` (listed as a test weakness) or `looks_wrong` (a bug candidate
for review) - and every anomaly one - `legal_corner_case`,
`unchecked_property` or `bug_candidate`. The agent writes no file: the script
renders each property as a PAC group in a `Section: TRACE-MINED CHECKERS` of a
scratch copy of the checker, and gates it - every name declared, a two-edge
property reads `$past(rst_n)`, no restatement of an existing property, lint
clean, PASS on the real RTL, every kept cover hit, no cover lost. `MUTANTS=1`
then runs the module's surviving mutants against the result and records which
it kills.

| Command | Inputs | Output | Evidence |
|---|---|---|---|
| `make mine MODULE=<m>` (`SHADOW=0`, `CAPTURE_OPTS=`, `MINE_OPTS=`); `make mine_again` | the passing runs, the checker, the RTL's declarations | `build/trace_mining/<m>/`: `traces.json`, `quality.md`, `candidates.md` and `.json` | kept inside each mine_traces run |
| `make mine_traces MODULE=<m>` (`MUTANTS=1`) | the candidates (refused if mined before the RTL file or checker last changed), the contract at HEAD, the checker, the testbench, the RTL | `build/mine_traces/<run>/`: the verdicts, the rendered section, the gate | `evidence/ai_runs/<date>_mine_traces*/` (`summary.md`, `candidates.md`, `quality.md`, `mined_section.sv`, `gate.json`) with a ledger row |
| `make mine_traces_show`, `make mine_traces_recheck` (no agent) | a scratch run | the verdict table, the notes, the section | - |
| `make mine_traces_promote MODULE=<m>` | the scratch checker | the section copied into `sva/` | the commit |

Feeds step 5 (new assertions) and step 7: each kept property becomes a
derived requirement `<module>.D<n>` with an imported link.

## 5. Mutation testing

How much of the RTL's behaviour the verification actually checks. Each
mutant is one small edit to one RTL file, made in a scratch copy (the real
tree is never written); `make lint` screens it, and the module's own
testbench and bound checker run against it. A survivor is either a gap or an
edit that changes nothing. Details:
[`tools/mutation/README.md`](tools/mutation/README.md), operators in
[`tools/mutation/OPERATORS.md`](tools/mutation/OPERATORS.md).

**The mutants.** The mechanical operators make the one-token faults (`make
mutants` lists them). `make ai_mutants` has the agent propose the faults that
need the design's meaning - a snapshot taken at the wrong end of a
transaction, a write-reject rule that lets one register through - which a
gate stores in `ai/mutants/<module>.json` only if the lines exist at one
place, the edit is small, real, new and lint-clean. They run beside the rest
as operator `AIM`, from the committed file, never from the agent. `make drop`
withdraws a weak one with its reason; `make mutants_check` lint-screens
every mutant with no simulation.

**A run.** Each module runs against its own target: `tb_<module>` for a unit
testbench, `tb_host_if` for `reg_file` and `spi_slave`, `tb_top` (or
`TARGET=tb_top_cocotb`) for `pmic_top`. The unmutated baseline must pass
first. Each outcome is appended to `progress.jsonl` as it lands, a hung
simulation is killed at ten times its baseline (`timeout`), and a failure of
the tool is `error`, not a result.

- **One-pass** - every mutant on the whole suite.
- **Two-pass** (`TWO_PASS=1`) - pass 1 runs every mutant on its suite's
  **fast slice**, a named, fixed list of the suite's own tests with a shorter
  random walk ([`tools/mutation/slices.py`](tools/mutation/slices.py):
  `host_if_fast`, 36 of the 109 `tb_host_if` tests; `top_fast`, 25 of the 80
  `tb_top_cocotb` tests; `--list` prints them). A slice kill is a kill; a
  survivor, timeout, lost-cover catch, kill with no failing check named, or
  kill by the short walk's closing checks alone goes to pass 2 on the whole
  suite, so every survivor in a record was judged on the whole suite. Why a
  slice kill is a kill is argued in the mutation README, with the comparison
  that checked it.
- **First-fail** (`FIRST_FAIL=1`) - each cocotb suite run stops at its first
  failing test; the kill names that test and the assertions that fired up to
  it. Survivors still run the whole suite (or slice). Works with either
  pass.
- **RESUME** - `make mutate RESUME=build/mutation/<run>` continues a stopped
  run, in whichever pass, repeating nothing; it refuses if the RTL, checkers,
  testbenches or slices changed since.

**After a run.** `make status` gives each module's score and open
survivors. `make judge` has the agent (RTL only, no tests) give each
undecided survivor a first opinion, `plausible` or `equivalent`, with its
argument; `make triage` asks the same before simulation, audited by it. The
decision is the designer's: `make decide IDS=... AS=equivalent|accepted|gap
WHY="..."`. The aim is no undecided survivor, not 100%.

| Command | Inputs | Output | Evidence |
|---|---|---|---|
| `make ai_mutants MODULE=<m>` (`COUNT=`) | the module's RTL, the mutants and refusals already recorded | `ai/mutants/<m>.json` (committed) | run folder, ledger row, the module record |
| `make mutate` (`MODULE=`, `OPERATORS=`, `SAMPLE=`, `IDS=`, `TWO_PASS=1`, `SLICE=`, `FIRST_FAIL=1`, `JOBS=`, `SIM_ARGS=`, `RESUME=`) | RTL, checkers and testbenches as committed; `SEED=` (default 1) for the random walk | `build/mutation/<run>/report.txt`, `results.json`, `progress.jsonl` | every outcome added to [`evidence/mutation/<module>.json`](evidence/mutation/) and `.md`, and [`evidence/mutation/README.md`](evidence/mutation/README.md) rewritten |
| `make judge`, `make triage` | the survivors (or every mutant) and the RTL | an opinion per mutant | added to the module record; run folder and ledger row |
| `make decide`, `make drop` | the designer's reason | - | added to the module record |

A record is never cut: every step adds to it, every mutant keeps its outcome
in every run, its **Now** section is each mutant's newest outcome and the
score over those, and its **History** lists every step with its date and
commit. Feeds step 6 (the `gap` decisions) and step 7 (`killed_by`: every
assertion that failed on each killed mutant).

## 6. Gap creation and closure, with mutant killing

This is the one step where a surviving mutant becomes a closed gap. The
`kill_mutants` task planned in [`ai/README.md`](ai/README.md) ("write the
property or test that kills a surviving mutant"; gate: "the mutant is killed
and the real RTL still passes") is this step, with `make close_mutate` as its
kill gate.

**A gap is created** by the designer: `make decide AS=gap WHY="what is not
checked"` on one or more survivors. Survivors decided `gap` with the same
reason form one **gap group** (`gap_groups` in
[`ai/scripts/close_gaps.py`](ai/scripts/close_gaps.py)); a mutant decided
again with a new reason moves to its newest decision.

**The agent closes it** in scratch
([`ai/tasks/close_gaps/RULES.md`](ai/tasks/close_gaps/RULES.md)). It sees that
module's checker and testbench, the shared helpers and the gap groups - never
the RTL, other modules or the mutation records - and may only add: new PAC
groups in the module's existing checker under a comment naming the groups it
closes; for a stimulus gap, test groups inserted into a SystemVerilog
testbench, or new cocotb tests appended below one
`# AI-written tests - gap closure` header in a cocotb suite, each with a
`Purpose:` docstring and `start_test` ... `check_sva`, driving the top-level
ports only. A gap it cannot close is reported as `needs_stimulus` or
`unclosable`, not forced. The gate: allowed paths only; RTL, checkers and
testbenches unchanged; no escape constructs (`force`, `$deposit`, file I/O,
`expect_fail`, ...); every earlier label kept; lint clean; the testbench
passes on the real RTL with the new checks bound, their covers hit and every
new cocotb test passing. One retry, shown the failures.

**The mutant is killed** twice: `make close_mutate` runs the gap mutants
against the scratch checkers, and after `make close_promote`, `make mutate
IDS=<ids>` on the real tree is the kill that counts, added to each mutant's
history in its record.

| Command | Inputs | Output | Evidence |
|---|---|---|---|
| `make decide AS=gap` | the survivors, the reason | the gap groups | the module record |
| `make close_gaps MODULE=<m>` (`IDS=`; `CLOSE_TARGET=tb_top_cocotb` in the environment for pmic_top's cocotb suite) | the gap groups, the checker, the testbench, the helpers | `build/gap_closure/<run>/out/` | `evidence/ai_runs/<date>_close_gaps*/`, ledger row, module record |
| `make close_mutate`, `make close_show`, `make close_recheck` (no agent), `make close_load FROM=` | a scratch or kept run | the kills against the scratch checkers, the diff | the module record |
| `make close_promote MODULE=<m>` (`APPROVE_EDITS=1` for a changed existing line or a testbench addition) | the scratch run | the checks and tests copied into `sva/` and `tb/` | the commit |
| `make mutate MODULE=<m> IDS=<ids>` | the real tree | the kill | the module record |

Two kinds of closure were made outside this step and use the same records:

- **Directed tests for the random walk's lost kills.** The host_if random
  walk is seeded, but its draws changed with the cocotb version (see Known
  limits), so cases it once reached were reached no more. Directed tests
  appended to `tb/telemetry/host_if/test_host_if.py` (3bddbf4, d84ae65,
  d4ff3c2) cover them, and the survivors were re-run with `IDS=`: the 2
  spi_slave survivors (5b474a9) and the 9 reg_file ones (5065ddb), all
  killed.
- **Reset-pulse gaps.** A reset pulse that starts and ends between two clock
  edges resets the DUT asynchronously while neither edge samples `rst_n` low,
  so a two-edge property guarded only by `$past(rst_n)` can fail on correct
  hardware, or miss a check. Lint rule P5 (step 8) finds the multi-edge
  sequences this reaches. The checkers that had such claims got a
  `Section: RESET-PULSE GAPS`: guarded copies over an asynchronously cleared
  out-of-reset helper, and the reset values on the first edge after any
  reset, with each original group's Purpose block pointing to its copy and no
  existing line changed. Eight checkers have one - `pwm_mask`, `pwm_stats`,
  `timestamp`, `fault_LED`, `pgood_gen`, `input_debounce`, `spi_slave`,
  `reg_file` (53e1d9f to a681b0b) - written by hand, with no agent run and no
  ledger row.

## 7. Traceability matrix

Which requirement each check verifies, which test exercises it, which faults
it catches, and what is left with no evidence at all. No agent and no
simulation: the matrix is built from the requirement tables in
[`requirements/`](requirements/) and the records already kept (the
contracts at HEAD, the checkers, the mutation records, the newest regression
builds' cover hits, the agent-run records). The same inputs give the same
bytes. Details: [`tools/traceability/README.md`](tools/traceability/README.md).

```
SYS.R<n> (README)  ->  <module>.R<n> (verbatim contract quote) / <module>.D<n> (kept mined property)
   -> PAC group in sva/: its assertion(s) and paired cover(s)
        -> cover hits per regression build  ->  the testbench that hit them
        -> killed_by in the mutation record ->  mutants caught, unique kills, tests through kills
        -> gap-closure groups naming it     ->  live survivors held against it
```

Ids are stable and never reused: a requirement that is not one is retired,
never deleted. Each quote is looked for at its source at HEAD on every build,
and flagged stale when gone. Links are **confirmed** (the designer has read
the check against the quote: counted in the headline), **imported** (read by
`make trace_seed` from a gated record: counted in brackets, unconfirmed) or
**inferred** (suggestions only, never counted). The gap report has twelve
sections, from requirements with no evidence to live survivors no
requirement owns.

| Command | Inputs | Output | Evidence |
|---|---|---|---|
| `make trace_seed` (`MODULE=`) | the shadow-model and expand_checkers clause tables, the kept trace-mined properties, the README | `requirements/<module>.json` and `system.json` - a first draft; a table that exists is never overwritten | the committed tables |
| `make trace_matrix` | the tables and every record above; cover hits from `$TBBUILD` (`~/build/sync_buck`) | `build/trace_matrix/`: `index.md`, `<module>.md`, `gaps.md`, `suggestions.md`, `matrix.csv`, `matrix.json` | - |
| `make trace_matrix RECORD=1` | the same, refused with an uncommitted tracked input or a failing self-check | the build kept | [`evidence/traceability/<date>_matrix/`](evidence/traceability/) with a row in [`evidence/traceability/ledger.md`](evidence/traceability/ledger.md) |
| `make trace_check` (`STRICT=1`, `FAST=1`) | the tables and their committed history, the build, `tools/traceability/fixtures/` | pass or fail | `trace_check.txt` in each recorded matrix |

The self-check holds the tables' form; ids unique and never reused against
every committed version of a table; every link target present; every input
read and hashed; the kill totals equal to the mutation records'; the labels
equal to a fresh parse of `sva/`; two builds byte-identical; and a fixture
module whose gaps are known in advance.

## 8. Lint rules

`make lint` runs the house-style linter
([`tools/lint/sv_lint.py`](tools/lint/sv_lint.py)) over the RTL, checkers and
testbenches: 25 rules in [`tools/lint/RULES.md`](tools/lint/RULES.md) -
headers (H1-H4), Purpose blocks (C1), block layout (S1-S6), naming (K1,
N1-N5), properties (P1-P5), binds (B1, B2) and stimulus timing (T1). It only
reports; it never rewrites a file. Accepted exceptions are in
`tools/lint/exemptions.txt`, each with its reason. Every gate that writes a
checker runs it on the scratch copy, so nothing reaches `sva/` that lint
refuses.

The two reset-guard rules:

- **P4** - a property that reaches back one edge (`$past`, `$stable`,
  `$changed`, `|=>`) reads `$past(rst_n)` or an out-of-reset helper.
- **P5** - P4 on the later edges: a property whose sequence spans forward
  (`##N`, `[*N]`, `[->`, `[=`, `nexttime`, `eventually`, `until`) reads a
  reset guard after its last multi-edge operator. Presence only; whether the
  guard covers each edge spanned is judgement. `make lint_self_check` runs
  the P4 / P5 fixture cases in `sv_lint.py`.

| Command | Output | Evidence |
|---|---|---|
| `make lint` (`RULES=`, `FILES=`) | the report; fails on any error | - |
| `make lint_report` | the same report, always exit 0 | - |
| `make lint_evidence` | `evidence/lint/<date>_lint.txt` | [`evidence/lint/README.md`](evidence/lint/README.md): the 1,681 findings of the 2026-11-13 clean-up, one by one |
| `make lint_self_check` | the P4 / P5 fixture cases | - |

## Current results

Each figure below is copied from the record named beside it; read the record
for the detail.

**Mutation**, from [`evidence/mutation/README.md`](evidence/mutation/README.md)
at ba5b7d0. Score = (killed + lint + covers + timeout) / (those + survived),
over each mutant's newest outcome. "Explained out" leaves out the survivors
decided equivalent or accepted. "Newest step" is the date and commit the
record gives for its newest step; some of those commits are on the work
branch a run was made from, and the record on this branch is the
`mutation: <module>, ...` commit.

| Module | Mutants | Agent-written | Killed | Lint | Covers | Survived | Score | Undecided | Explained out | Newest step |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `fault_LED` | 224 | 86 | 206 | 18 | 0 | 0 | 100.0% | 0 | 100.0% | 2026-12-28 7eecbc8 |
| `fault_arbiter` | 321 | 128 | 257 | 31 | 0 | 33 | 89.7% | 0 | 100.0% | 2026-12-21 b5badcd |
| `fault_cause` | 246 | 110 | 222 | 22 | 0 | 2 | 99.2% | 0 | 100.0% | 2026-12-21 c8d89d0 |
| `hiccup_timer` | 55 | 12 | 39 | 11 | 0 | 5 | 90.9% | 0 | 100.0% | 2026-12-21 4a7780a |
| `input_debounce` | 85 | 16 | 79 | 3 | 0 | 3 | 96.5% | 0 | 100.0% | 2026-12-28 055a6c9 |
| `input_sync` | 27 | 5 | 20 | 7 | 0 | 0 | 100.0% | 0 | 100.0% | 2026-12-21 9aa2883 |
| `pgood_gen` | 90 | 18 | 77 | 12 | 0 | 1 | 98.9% | 0 | 100.0% | 2026-12-28 26b109f |
| `pmic_top` | 533 | 380 | 482 | 13 | 2 | 36 | 93.2% | 1 | 97.5% | 2026-12-16 e5eacd6 |
| `pwm_mask` | 71 | 11 | 57 | 10 | 0 | 4 | 94.4% | 0 | 100.0% | 2026-12-28 53e1d9f |
| `pwm_stats` | 123 | 23 | 112 | 10 | 0 | 1 | 99.2% | 0 | 100.0% | 2026-12-28 26e6ee6 |
| `reg_file` | 1705 | 531 | 1383 | 229 | 0 | 93 | 94.5% | 0 | 100.0% | 2026-12-27 d4ff3c2 |
| `reset_sync` | 22 | 2 | 17 | 5 | 0 | 0 | 100.0% | 0 | 100.0% | 2026-12-21 82aa2e6 |
| `soft_start` | 173 | 50 | 151 | 17 | 0 | 5 | 97.1% | 0 | 100.0% | 2026-12-21 369cd37 |
| `spi_slave` | 657 | 67 | 565 | 49 | 0 | 43 | 93.5% | 0 | 100.0% | 2026-12-29 a681b0b |
| `strike_counter` | 151 | 33 | 117 | 28 | 0 | 6 | 96.0% | 0 | 100.0% | 2026-12-21 c1bb1bb |
| `supervisor` | 285 | 76 | 232 | 41 | 0 | 12 | 95.8% | 0 | 100.0% | 2026-12-21 0e8a690 |
| `timestamp` | 46 | 5 | 44 | 0 | 0 | 2 | 95.7% | 0 | 100.0% | 2026-12-28 5c6fdb5 |
| **all** | **4814** | **1553** | **4060** | **506** | **2** | **246** | **94.9%** | **1** | | |

No timeouts and no mutant left unrun. `reg_file` and `spi_slave` were last
run two-pass with first-fail (9a85955, ba5b7d0); the 9 `reg_file` and 2
`spi_slave` random-walk survivors were then killed by the directed tests
(5065ddb, 5b474a9). Of the 246 survivors, 185 are decided equivalent and
48 accepted, each with its reason in its record; the other 13 are
`pmic_top`'s - 12 decided gap and still to close, and 1 not yet decided -
which is why its explained-out score is 97.5%.

**Shadow models**, from the ledger: 35 runs. The newest, A364 to A379
(2026-12-21), modelled 16 of the 17 modules - all but `pmic_top` - each with 0
divergence classes over its profile's seeds and clocks (4 x 2,000 up to
8 x 60,000). Each model covers the clauses it lists, not always all of them:
`reg_file` 75 of 76, `spi_slave` 60 of 64.

**Checker sections added by the gated steps**, in `sva/` at ba5b7d0:
`CONTRACT-EXTRACTED CHECKERS` in 5 checkers (`fault_arbiter`, `pgood_gen`,
`pmic_top`, `pwm_stats`, `timestamp`), `TRACE-MINED CHECKERS` in 15, and gap
closure groups in 9. The hand-written `RESET-PULSE GAPS` sections in 8
checkers hold 110 assertions and 95 covers between them.

**Traceability**, run T1 in
[`evidence/traceability/ledger.md`](evidence/traceability/ledger.md)
(2026-12-27, at f2371ea;
[`index.md`](evidence/traceability/2026-12-27_matrix/index.md)):

| | Confirmed links (headline) | With imported links (unconfirmed) |
|---|---:|---:|
| Requirements | 449 in 18 tables, 375 calling for dynamic evidence | |
| Links confirmed | 0 of 485 | |
| Gap 1: no assertion, cover or test | 375 | 297 |
| Gap 4: linked assertions killed nothing | 0 | 21 |
| Gap 5: no test exercises it | 375 | 297 |
| Gap 6: orphan assertions / covers | 345 / 485 | 250 / 376 |
| Gap 7: live survivors no requirement owns | 62 of 62 | 62 of 62 |
| Evidence read | 345 assertions, 485 covers, 4059 killed mutants, 18 builds | |
| Stale inputs; self-check | 10; 0 errors, 10 warnings - pass | |

While no link is confirmed, every headline gap holds every requirement: that
is the true state of a seeded draft, not a fault of the tool.

**Agent runs**, from [`evidence/ai_runs/ledger.md`](evidence/ai_runs/ledger.md):
A1 (2026-11-14) to A410 (2026-12-23), 410 runs - 203 write_mutants, 94
close_gaps, 45 mine_traces, 35 shadow_model, 25 judge_survivors, 8
expand_checkers. Every row's Verdict column still reads `pending`: the
designer's sign-off is still to come.

**Lint**: `make lint` at ba5b7d0 - 57 files, 0 errors, 0 warnings, 10
exempted; `make lint_self_check` - 13 cases, ok. The newest saved report,
[`evidence/lint/2026-11-13_lint.txt`](evidence/lint/), is from before P5.

**RTL change requests**
([`evidence/rtl_change_requests.md`](evidence/rtl_change_requests.md)): R1
done (820cc71); R2 to R6, raised by `pmic_top` gap closure, open for the
designer.

## Known limits

- **No formal verification.** No property in this flow is proved; there is
  no SymbiYosys or other formal run in the repository. Every assertion holds
  on the clocks a simulation reached, not in general. The matrix keeps its
  formal column, empty.
- **cocotb attribution is suite-level.** A cocotb suite's regression is one
  run with one cover file, so cover hits credit the suite, not a test; a
  single test is credited only through a mutant it failed on that a linked
  assertion also caught. With `FIRST_FAIL=1` a kill names only the first
  failing test. No test was rerun alone for per-test attribution.
- **The random walk depends on the cocotb version.** The walk's seed is fixed
  (`SEED=`, default 1), so a run repeats on one installation, but cocotb
  derives each test's seed from the run's seed and the test's name, and that
  derivation changed with the cocotb version: cases the 2026-12-01 walk
  reached were no longer reached (the note above the directed tests in
  `tb/telemetry/host_if/test_host_if.py`). The slice argument in the mutation
  README is written for cocotb 1.9. The mutation records do not store the
  cocotb version, so record it beside each run (`make setup_check` prints
  it).
- **Two mutation records predate their checker's newest sections.**
  `reg_file`'s newest step (d4ff3c2, recorded in 5065ddb) comes before its
  `RESET-PULSE GAPS` section (a681b0b, 63 assertions), and `pmic_top`'s
  (2026-12-16) before its contract-extracted (a3c819a) and trace-mined
  (b5c48c9) sections. Their scores do not yet count those checks.
- **No suite in the repository makes an unsampled reset pulse.** The
  reset-pulse sections pass on every suite, but no suite pulses `rst_n`
  between two edges; a681b0b records one host_if run outside the repository
  with about 16,000 such pulses.
- **Traceability links are not confirmed.** All 485 stored links are imported
  by the seeding (0 confirmed), and the tables are a first draft whose clause
  boundaries come from the shadow-model segmentation, not yet reviewed. The
  trust in an imported link is the trust in its record's gate, which checks
  that a property is legal, passes and hits its cover - not that it checks
  the quote it is filed under. T1 was built at f2371ea, before the
  reset-pulse sections and the later mutation re-runs, with 10 stale inputs
  flagged.
- **Per-requirement mutation scores are kill-attributed**, not an
  independent fault sample per requirement, and a live survivor no
  requirement owns (gap 7: all 62 at T1) counts against none.
- **`pmic_top` has no shadow model.** There is no profile for it in
  `tools/shadow/profiles/` and no run in the ledger: its contract describes
  how it wires the blocks, not its behaviour at its pins, so a model from the
  contract alone waits on a top-level description.
- **`tb_host_if` reads INCONCLUSIVE.** Four covers of `input_debounce`'s
  trace-mined section - `c_long_count_is_assert_window`,
  `c_agree_low_clears_counter`, `c_agree_high_clears_counter`,
  `c_abandoned_assert_count_cleared` - are never hit in that build: its
  wrapper instances `input_debounce` symmetric and short, as the SPI line
  filters, and never reaches them (295 of 299 covers hit; they are hit in
  `input_debounce`'s own testbench). The gated steps that run this suite
  measure against that baseline cover by cover.
- **Verilator is two-state** and starts every register at 0, so a mutant
  that removes a reset to 0 survives unless the reset comes again with the
  register away from 0.
- **Cover hits are those of the newest regression builds on the machine
  that built the matrix** (`$TBBUILD`), which may be older than the
  checker; a recorded matrix hashes every cover file it read.

## Running it

From `verif_automation/`, with the `sim/` toolchain installed (`make
setup_check` says what is missing) and, for the agent steps, the agent
installed and logged in (`make ai_check`):

```
make lint && make lint_self_check                 the checkers and testbenches are clean
make contract                                     the contracts, at HEAD
make shadow MODULE=pgood_gen                      a model from the contract; the harness and the gate decide
make expand MODULE=pgood_gen                      the clauses the checker misses
make mine MODULE=pgood_gen                        candidates, anomalies, quality report
make mine_traces MODULE=pgood_gen MUTANTS=1       verdicts and gated properties; survivors rerun
make ai_mutants MODULE=pgood_gen                  design-aware mutants, gated
make mutate MODULE=pgood_gen                      a mutation run - no agent
make mutate MODULE=spi_slave TWO_PASS=1 FIRST_FAIL=1 JOBS=2     a cocotb suite, fast slice first
make mutate RESUME=build/mutation/<run>           continue a stopped run
make status MODULE=pgood_gen                      the score and the open survivors
make judge MODULE=pgood_gen                       an opinion on each undecided survivor
make decide IDS=<id> AS=gap WHY="..."             the designer's decision
make close_gaps MODULE=pgood_gen                  checks for the gap groups, in scratch
make close_mutate MODULE=pgood_gen                the gap mutants against them
make close_promote MODULE=pgood_gen               into sva/ (and tb/)
make mutate MODULE=pgood_gen IDS=<ids>            killed on the real tree
make trace_check && make trace_matrix             the matrix and its self-check
make trace_matrix RECORD=1                        keep it as evidence
```

Each `*_show` target reads a scratch run, each `*_recheck` reruns a gate with
no agent, and each `*_load FROM=<evidence/ai_runs folder>` rebuilds a kept
run in scratch. Every promote is the designer's call, after reading the run.
