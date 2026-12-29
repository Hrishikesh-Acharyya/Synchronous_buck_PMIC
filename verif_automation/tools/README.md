# verif_automation/tools

Deterministic verification tools. No AI is involved here: each tool is a
script with fixed rules, run from `make` or CI, and gives the same answer on
the same input every time. Their reports go to `verif_automation/evidence/`.

The handwritten verification (testbenches in `tb/`, bound checkers in
`sva/`) stays where it is. These tools check that work, or produce inputs for
it. They never replace it.

## Layout

| Folder | Tool | Status |
|---|---|---|
| `lint/` | `sv_lint.py`: house-style linter for the RTL, checkers and testbenches. Rules are in `lint/RULES.md`, accepted exceptions in `lint/exemptions.txt` | in use |
| `common/` | `svparse.py`: the SystemVerilog reader the other tools share - tokens, headers, parameters and ports with their comments, a statement tree of every procedural block, and every module instance with its connections | in use |
| `contract/` | `extract_contract.py`: each module's contract - header, parameters, ports, never its body - as JSON and Markdown in `build/contract/`, with the gaps (anything undescribed) | in use |
| `mutation/` | `mutants.py` finds the mutation sites (operators in `mutation/OPERATORS.md`); `run_mutation.py` makes each mutant in a scratch copy of the RTL (never the real files), runs the module's own testbench and checker on it, and reports what survived | in use |
| `shadow/` | the differential harness: runs a shadow model of one module - written from its contract by the `shadow_model` AI task, or by hand - beside the real RTL with seeded constrained-random stimulus, and reports every clock they disagree on (`shadow/README.md`) | in use |
| `traceability/` | traceability matrix: contract clause, then the property or cover that checks it, then the test that exercises it - requirement tables in `requirements/` with stable ids, a matrix and gap report built from the recorded evidence, a self-check with fixtures (`traceability/README.md`) | in use |
| `trace_mining/` | trace mining: captures the waveforms of a module's passing runs (its testbench, and the shadow harness's stimulus) and lists candidate invariants - rules no sampled clock broke, with their support - for a person or the `mine_traces` AI task to judge (`trace_mining/README.md`) | in use |

Each tool gets its own folder with its script(s), a `RULES.md` or `README.md`
saying what it checks and what it does not, and any configuration it needs.

## Commands

From `verif_automation/`, which has its own Makefile, separate from
`sim/Makefile` (that one runs the verification suites):

| Command | What it does |
|---|---|
| `make help` | list the commands |
| `make lint` | lint; fails on any error. `RULES=H1,C1` runs a subset; `FILES=` names files or folders from the repository root |
| `make lint_report` | the same report, always exit 0 (for reading the backlog) |
| `make lint_evidence` | save the full report as `evidence/lint/<date>_lint.txt` |
| `make contract` | extract every module's contract to `build/contract/` |
| `make mutants` | list the mutants without running them (`MODULE=`, `OPERATORS=`, `SAMPLE=`, `SEED=`) |
| `make mutants_check` | health check of the mutant generator: every mutant lint-screened, none simulated |
| `make setup_check` | check that the tools these commands need are installed |
| `make ai_mutants` | the AI step that writes mutants: Claude Code, read-only, proposes design-aware faults for each module; a deterministic gate stores the ones that pass in `ai/mutants/`, and `make mutate` runs them as operator AIM (`MODULE=`, `COUNT=`, `MODEL=`, `DRY=1`); see `../ai/README.md` |
| `make mutate RESUME=build/mutation/<run>` | continue a mutation run that was stopped - nothing already done is repeated |
| `make judge` | the AI step: Claude Code, read-only, judges each undecided survivor in the module records a real gap or equivalent, and adds the judgement to the record (`MODULE=`, `MODEL=`, `RESUME=`, `DRY=1`); see `ai/README.md` |
| `make triage` | the same judgement made before simulation, on every mutant that passes lint (`MODULE=`, `CHUNK=`, `MODEL=`, `RESUME=`, `DRY=1`); see `ai/README.md` |
| `make mutate` | mutation testing; all modules take hours (`MODULE=`, `OPERATORS=`, `SAMPLE=`, `SEED=`, `JOBS=`, `IDS=`, `SIM_ARGS=`, `TRIAGE=`, `AUDIT=`) |
| `make status` | each module's mutation record in a few lines: the score, and the survivors still to decide or close (`MODULE=`) |
| `make decide` | record your decision on survivors in the module's record: `IDS=<id>,<id> AS=equivalent\|accepted\|gap WHY="the reason"` |
| `make drop` | withdraw AI-written mutants after reading them: `IDS=<id>,<id> WHY="the reason"` - no longer run, kept in the record with the reason |
| `make ai_check` | check that Claude Code is installed, logged in, answers in the tasks' form, can read the RTL and cannot read the testbenches |
| `make mine` | trace mining: capture a module's passing runs as VCD and list candidate invariants (`MODULE=`, `SHADOW=0`, `MINE_OPTS=`); `make mine_again` mines the captured traces again |
| `make check_scripts` | syntax check of every script under `tools/` and `ai/` |
| `make trace_seed` | seed the requirement tables in `requirements/` from the clause tables of the shadow-model and expand_checkers runs, the kept trace-mined properties and the README - a first draft for review; a table that exists is left alone (`MODULE=`) |
| `make trace_matrix` | build the requirements traceability matrix and gap report in `build/trace_matrix/` from the requirement tables and the recorded evidence, no simulation; `RECORD=1` keeps it in `evidence/traceability/` with a ledger row |
| `make trace_check` | self-check of the matrix: tables, ids never reused, links, inputs, kill totals against the mutation records, labels against a fresh parse, determinism, fixtures; fails on any error (`STRICT=1`, `FAST=1`) |

Generated output (contracts, mutation runs) goes to `verif_automation/build/`,
which is not committed; anything kept as a record is copied into `evidence/`.

## Language

Python, standard library only, so they run on any machine that runs the
cocotb suites. A tool that needs a real SystemVerilog parser (pyslang) will
say so in its README; that package is installed on the machine that runs the
tool, not vendored here.
