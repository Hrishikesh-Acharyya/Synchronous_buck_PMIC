# verif_automation/ai

AI-assisted verification: an AI agent writes and judges verification work,
and the simulator decides whether that work holds. This folder holds
what the agent is asked to do and the scripts that run it. Every run kept as
a record - accepted or not - goes to `verif_automation/evidence/ai_runs/`.

## The agent

The agent is **Claude Code**, Anthropic's command-line coding agent. It runs
on the designer's own machine under the designer's existing subscription, with
no API key or per-token billing. The scripts here start it in its
non-interactive mode (`claude -p`), with the tools and paths each task
allows. (They do not use `--bare`: that mode needs an API key and ignores a
subscription login.)

Help with writing these scripts and tools is ordinary tooling work and is not
counted as an AI run. Only runs of the agent through `verif_automation/ai/`
count.

## Ground rules

1. **The agent never edits RTL.** `rtl-systemverilog/` and `rtl-verilog/`
   are read-only to it, enforced by the run script's permission settings, not
   by asking. If it thinks the RTL is wrong, it writes a change request to
   `verif_automation/evidence/rtl_change_requests.md`, and the designer decides.
2. **It writes only where its task allows.** Each task lists the paths it may
   write; every other path is denied.
3. **The simulator is the judge.** Nothing the agent writes is accepted on
   its own word. A new property must compile, pass on the real RTL and kill
   the mutants it was written for; a new test must pass and add coverage.
4. **Independence where it matters.** When the agent writes a checker or
   model, it is given the contract (`tools/contract`), not the RTL body, so it
   cannot copy the design's own mistakes. When it works on the design itself -
   writing mutants, judging mutants - it reads the RTL and is kept away from
   the testbenches and checkers, so its work is about the design and not
   about what the tests happen to catch.
5. **Everything is disclosed.** Every run is logged: what it was asked, what
   it was given, what it produced, what checks ran, what was accepted or
   rejected and why, and the agent's own mistakes. A rejected or wrong output
   is logged the same as an accepted one.

## The tasks, in the order they are used

| Step | Command | Who does it |
|---|---|---|
| 1. write the design-aware mutants | `make ai_mutants` | the agent proposes; a deterministic gate decides what is kept |
| 2. check every mutant is legal code | `make mutants_check` | the tools, no AI |
| 3. simulate every mutant | `make mutate` | the tools, no AI |
| 4. judge the survivors | `make judge` | the agent gives a first opinion |
| 5. decide each survivor | `make decide` | the designer |

### Closing the gaps

Once survivors are decided as `gap`, a second agent task writes the missing
checkers (`tasks/close_gaps/`, rules in `tasks/close_gaps/RULES.md`). It works
in a scratch folder (`verif_automation/build/gap_closure/`, git-ignored), sees only that module's checker
and testbench plus the shared checker helpers (never the RTL), and may only
add: no RTL; new checks are appended to the module's existing checker in a marked "Gap closure" section, never a new file, and earlier checkers are never deleted or weakened, no `sva_pkg.sv` change
without the designer's say. Editing an earlier checker is allowed only to
improve it and only applied with `APPROVE_EDITS=1`.

| Step | Command | Who does it |
|---|---|---|
| 6. write checkers in scratch | `make close_gaps MODULE=<m>` | the agent; a deterministic gate checks lint and that the testbench passes on the real RTL |
| 7. read the result | `make close_show MODULE=<m>` | the designer |
| 8. run the gap mutants against them | `make close_mutate MODULE=<m>` | the tools, no AI |
| 9. copy into `sva/` | `make close_promote MODULE=<m>` | the designer |
| 10. verify on the real tree | `make mutate MODULE=<m> IDS=<ids>` | the tools, no AI |

Every step is logged to `evidence/ai_runs/` and the module's record, rejected
runs included.

A gap the testbench never stimulates needs new stimulus, which the agent
writes under the same insertion-only rules: test groups inserted into a
single-file SystemVerilog testbench, or, for the cocotb suite that tests
`reg_file` and `spi_slave` (`tb/telemetry/host_if`), new cocotb tests appended
to its test module below one `# AI-written tests - gap closure` header, so the
designer's tests and the agent's are kept apart in the file. Each new test
keeps the suite's structure (a `Purpose:` docstring, `start_test` ...
`check_sva`), uses the suite's own helpers, drives only the top-level ports,
and must run and pass on the real RTL before the gate accepts it. Stimulus
the agent cannot write there is reported as `needs_stimulus`, not forced.

Nothing in steps 1 or 4 writes a checker or a test, and nothing the agent
says changes a score: the score comes from step 3 alone.

### Expanding the checkers

Mutation testing finds what the checkers miss for the faults it tries. A
second question needs no mutants: does each module's checker check what the
module promises? `tasks/expand_checkers/` (rules in
`tasks/expand_checkers/RULES.md`) gives the agent the module's contract as
`make contract` extracts it - the file header, the parameters and the ports,
never the body - with that module's checker, its testbench and the shared
checker helpers, and never the RTL. The agent lists the contract's clauses,
names for each the existing assertions that check it, and adds the missing
ones to a copy of the checker, in a section of its own below the handwritten
and gap-closure groups, opened by a `Section: CONTRACT-EXTRACTED CHECKERS`
banner between two `////////` rule lines, each as a PAC group - property,
assertion and a cover on its antecedent - in the house layout of
`sva/template_sva.sv` and the checker's own groups. A clause it cannot check from
there is reported with its reason - `needs_stimulus`, `needs_dut_port`,
`scoreboard`, `cross_module`, `static` or `untestable` - not forced. The
testbench is read-only in this task.

It works in a scratch folder (`verif_automation/build/checker_expansion/`,
git-ignored) and may write only `out/sva/<checker>` and `out/pkg_request.md`.
The same rules as for closing the gaps hold: additions only, every earlier
label kept, no `sva_pkg.sv` change without the designer's say, an edit to an
existing line only with `APPROVE_EDITS=1`. The step refuses a contract that
was not extracted at HEAD.

The gate is deterministic, and it measures coverage label by label. The
testbench is run once with the unchanged checker before the agent is asked,
and again with the new one, and the gate reads both runs' `result.tsv`,
`covers.tsv` and `asserts.tsv`:

1. only the allowed paths were written, and the repository did not change;
2. no escape constructs, every earlier assertion, cover and property is
   still there, and the Contract-extracted checkers banner is present once,
   in the house form, below every existing group and above `endmodule`, with
   every new label below it. (Note: "present once" counts only the banners
   the run adds. A checker that already has a Contract-extracted checkers
   section from an earlier run keeps that banner as an existing line; the
   run must add exactly one new banner, below every existing line - the
   earlier section included - so a module can take a second contract run.
   A run that adds no banner, or two, is refused);
3. the answer matches the file: every label it names as added is new, every
   new label belongs to a clause, every new assertion has a paired cover
   (`c_<name>` for `a_<name>`), and every label cited as already checking a
   clause exists;
4. `make lint` accepts the checker;
5. the module's testbench passes on the real RTL with verdict PASS - a zero-hit
   cover makes a run INCONCLUSIVE, and that is not a pass here;
6. every new cover is hit, every new assertion's cover is hit, no cover that
   was hit before is now at zero, and the assertions armed rise by exactly
   the number added.

| Step | Command | Who does it |
|---|---|---|
| 1. extract the contracts at HEAD | `make contract` | the tools, no AI |
| 2. add the missing checks in scratch | `make expand MODULE=<m>` | the agent; the gate above decides |
| 3. read the result | `make expand_show MODULE=<m>` | the designer |
| 4. copy into `sva/` | `make expand_promote MODULE=<m>` | the designer |

`make expand_recheck` runs the gate again with no AI, after a hand edit of the
scratch file, and `make expand_load FROM=<folder>` brings a run kept in
`evidence/ai_runs/` back into scratch and gates it. Every run is kept in
`evidence/ai_runs/` with a row in its ledger, rejected runs included.

```
make contract                              the contracts, at HEAD
make expand MODULE=pgood_gen DRY=1         write the prompt and the command, call nothing
make expand MODULE=pgood_gen               the agent adds checks; the gate decides
make expand_show MODULE=pgood_gen          the clause table, the new covers' hits, the diff
make expand_promote MODULE=pgood_gen       copy into sva/ (APPROVE_EDITS=1 if existing lines changed)
```

For `pmic_top`, whose checker only its cocotb suite binds, set
`CLOSE_TARGET=tb_top_cocotb` in the environment, as for closing the gaps.

### Shadow models

A checker and a model written by the same hand from the same reading share
its mistakes. `tasks/shadow_model/` (rules in `tasks/shadow_model/RULES.md`)
has the agent write a **shadow model** of one module - a Python class that
predicts every output on every clock - from the module's contract alone, as
`make contract` extracts it, and the differential harness
(`../tools/shadow/`) runs it beside the real RTL. The agent is given the
contract, the package's constants, the model API (`tools/shadow/API.md`), the
unit's interface as built (parameter values, port widths, clock and reset)
and the stimulus profile. It is never given the RTL, the module's checker or
its testbench: the run's permission settings deny every read of
`rtl-systemverilog/`, `rtl-verilog/`, `sva/`, `tb/`, `sim/`, the repository's
other folders, the other scratch runs and the run's own harness build, and
the settings file is kept in the run record. It may write one file,
`out/models/<unit>_model.py`, in a scratch folder
(`verif_automation/build/shadow_model/`, git-ignored). The step refuses a
contract that was not extracted at HEAD.

The harness drives the unit's inputs with seeded constrained-random stimulus
derived from the contract's ports - the reset held at the start of every
seed and now and then in mid-run, every input changed on the falling edge -
steps the model once per rising edge with the inputs the unit sampled, and
compares every output the model does not leave undefined (`None`). Each
difference is a divergence; divergences are grouped into classes (one per
output, and for a single bit one per pair of values), and the report gives
each class's clocks, its episodes and the clocks leading to its first
episodes. The designer tunes the stimulus per unit in
`tools/shadow/profiles/<unit>.json`: parameter overrides that make long
counts reachable, a PWM generator for a PWM input, how often each input
changes, the reset's length and rate, and the run's size.

The gate is deterministic. After each request:

1. only `out/models/<unit>_model.py` was written, and the RTL, checkers and
   testbenches did not change;
2. the model is plain computation: it imports only pure standard modules
   and has no file I/O, process, `eval`/`exec`, dunder access or path into
   the repository (`tools/shadow/model_check.py`);
3. it imports, builds, resets and steps in a separate, isolated interpreter,
   answering exactly the unit's outputs;
4. every clause in the answer is quoted exactly from the contract.

A request that passes is run in the harness, and then:

5. the harness ran every configured seed for the configured clocks, and the
   model never broke;
6. every divergence class of the run is explained in the answer: a
   `design_bug` citing the clause it breaks, quoted from the contract, or a
   `contract_ambiguity` quoting the unclear words. A class the answer calls
   a `model_error` must be gone on the next run; one still diverging, or not
   named, is unexplained.

A request that fails 1-4 is asked again, shown why; one that leaves classes
unexplained is shown the divergences and asked to fix the model or classify
them - up to four requests in all. A `design_bug` or `contract_ambiguity`
is a **candidate change request**: the run's summary lists it for the
designer, and nothing is changed because of it. The RTL is never edited; it
stays the specification until the designer decides. There is no promote
step: the model is evidence, kept with the run.

| Step | Command | Who does it |
|---|---|---|
| 1. extract the contracts at HEAD | `make contract` | the tools, no AI |
| 2. write the model; run it beside the RTL | `make shadow MODULE=<m>` | the agent writes and explains; the harness and the gate above decide |
| 3. read the result | `make shadow_show MODULE=<m>` | the designer |
| 4. decide each candidate change request | - | the designer |

`make shadow_recheck` runs the gate and the harness again with no AI - after
a hand edit of the scratch model, or with another `SEEDS=` or `CYCLES=` - and
`make shadow_load FROM=<folder>` brings a run kept in `evidence/ai_runs/`
back into scratch and checks it. Every run is kept in `evidence/ai_runs/`
with a row in its ledger, rejected runs included: the command, the settings
file, every prompt, response and gate result, each harness run's divergences
report and summary, the model and the contract.

```
make contract                                  the contracts, at HEAD
make shadow MODULE=pgood_gen DRY=1             write the prompt, the command and the settings, call nothing
make shadow MODULE=pgood_gen                   the agent writes the model; the harness and the gate decide
make shadow MODULE=pgood_gen SEEDS=8 CYCLES=5000   a longer run
make shadow_show MODULE=pgood_gen              the clause table, the divergence classes and verdicts, the model
make shadow_recheck MODULE=pgood_gen           the gate and the harness again, no AI
```

The harness drives one clock, so a unit with none, or with several, is
refused until its profile names the clock.

### Trace-mined checkers

`make mine` (`../tools/trace_mining/`, no AI) records every signal of a
module at every clock of its passing runs - its own testbench and the shadow
harness's random stimulus, captured in rounds of more seeds and longer runs
until a round adds nothing new to what the traces reached - and lists the
rules from a fixed set of templates that no sampled clock broke: candidate
invariants. A candidate is not a fact: a rule a weak stimulus never broke can
be a coincidence. It also lists **anomalies**: rules that held on a large
support but broke a few times - a quiet signal that pulsed once, a value
that changed with nothing to change it, a counter's odd step, a state step
seen once - each break with a window of the module's signals around it.
Since, the miner also mines rules over three signals, arithmetic and
conditional relations, copies up to four clocks back, change correlations
and startup rules; restates rules over signals the checker cannot see with
a definition over its ports (or one clock later through a port that copies
them); and lists apart, unjudged, the candidates a checker assertion
already says (`L1`, ...), a port wishlist, rare and unreached behaviour and
a testbench-against-shadow differential (`tools/trace_mining/README.md`).
Since also, the "already checked" split is decided by logic - the
checker's assertions and helper models are proved to imply the candidate
in every build (`tools/trace_mining/implied.py`) - candidates that most
likely say only how the stimulus is paced are listed apart (`P1`, ...),
the arithmetic and conditional relations have near-rules too, and each
differential rule is tested directly on the other kind's traces.
`tasks/mine_traces/` (rules in `tasks/mine_traces/RULES.md`) gives the agent
the candidates and anomalies, the trace-quality report (`quality.md`: what
the traces reached and what they cannot speak about), the module's contract
as `make contract` extracts it, its checker and the shared helpers, its
testbench, and a read-only copy of its RTL file - the specification, read to
understand the module and never to be corrected. The agent gives every
candidate one verdict, with the reason:

- `intended` - the module promises it and no existing assertion checks it:
  the agent writes the property (or, when the checker cannot see a signal
  it names, restates it over the checker's own ports and `$past` where it
  can - a registered copy is `$past` of its source - and otherwise reports
  that it needs a `dut_` port);
- `already_checked` - existing assertions, named, would fail if it broke;
- `coincidence` - not promised; it held because the stimulus never did
  something legal. Listed in the summary as a test-weakness note;
- `looks_wrong` - the contract or the comments say otherwise, so the traces
  may show a fault. Listed as a bug candidate for human review.

and every anomaly one verdict, after reading the window of each break:

- `legal_corner_case` - the break is legal and the mined rule too strong;
  the agent may give the weaker property that does hold;
- `unchecked_property` - the break shows a promise no assertion checks; the
  agent gives that property (never the mined rule the break fails);
- `bug_candidate` - the break looks like a fault. Listed for human review
  with the window of each break; no property is given.

Neither `coincidence`, `looks_wrong` nor `bug_candidate` is acted on. The
agent has the read tools only and
writes no file: the script renders each property as a PAC group in the house
form, with a one-line `// mined:` note giving its template and support, in a
section of its own below every existing line of a scratch copy of the
checker, opened by a `Section: TRACE-MINED CHECKERS` banner. The gate is
deterministic:

1. the repository did not change during the run;
2. every candidate and every anomaly is judged once, with a reason; cited
   labels exist; an intended candidate the checker can express carries a
   property, one it cannot may carry a restated one, an unchecked-property
   anomaly carries one, a legal corner case may, nothing else does - a
   failed answer is asked for again, once;
3. per property: its labels are new; the property and cover are single
   expressions in the checker's own names, with no escape construct; one
   that spans two edges reads `$past(rst_n)`; with whitespace, parentheses
   and that guard ignored, it is no existing property's body and no other
   kept one's. SystemVerilog's own words - casts such as `int'(x)`,
   `unsigned'(x)`, `logic'(x)` and width casts, and `inside` - pass the name
   check, which still refuses any other name the checker does not declare;
   the `$past` guard is asked for only when the module has a reset, in the
   checker's name for it (a module with none, `reset_sync`, is left to lint
   P4 in step 4 and its out-of-reset helper);
4. `make lint` accepts the checker;
5. the module's testbench passes on the real RTL with verdict PASS;
6. every kept cover is hit, no cover hit before drops to zero, and the
   assertions armed rise by exactly the number kept.

A property that fails steps 3 to 6 is dropped and listed with the reason; the
rest are kept, and steps 4 to 6 run again until none is dropped. With
`MUTANTS=1` the module's surviving mutants (its mutation record) are then run
against the new checker, and each kill is recorded with every assertion that
failed, so a kill that only a kept property makes can be told from one the
checker already made.

| Step | Command | Who does it |
|---|---|---|
| 1. extract the contracts at HEAD | `make contract` | the tools, no AI |
| 2. mine the candidates | `make mine MODULE=<m>` | the tools, no AI |
| 3. judge them and write the properties | `make mine_traces MODULE=<m>` | the agent; the gate above decides |
| 4. read the result | `make mine_traces_show MODULE=<m>` | the designer |
| 5. copy into `sva/` | `make mine_traces_promote MODULE=<m>` | the designer |

The summary lists the candidates by verdict, then the anomalies: a table of
every near-rule with where it broke and its verdict, the bug candidates with
each event's window, the unchecked properties and the legal corner cases.
A break that follows, within the miner's window, an input or reset pulse
no clock edge sampled (it started and ended between two edges) is marked
"after an unsampled pulse" there, as in the miner's own report.
The ledger row counts both sets of verdicts.

Limits. The miner's templates are over one or two signals, its windows at
most `max_delay` (8) clocks, and the drafted properties use only what
Verilator 5 accepts - no `##` delays, repetition, `until` or `s_eventually`,
so a wait is a `$past` chain. A rule that needs a model, three signals, or
arithmetic between signals is not mined; a near-rule broken often is not an
anomaly. A module with a cocotb testbench (`reg_file`, `spi_slave`,
`pmic_top`) has only its shadow-harness trace, and one with no shadow
profile only its testbench trace; where the profile's stimulus is weak,
`quality.md` names what it never did.
Since: those three are captured from their cocotb suites too - `reg_file`
and `spi_slave` from the host-interface suite (`tb_host_if`), beside their
shadow traces, and `pmic_top` from the whole-supervisor suite
(`tb_top_cocotb`), at its top level: its own ports and wires, every signal
`pmic_top_sva` sees. Each capture runs a slice of its suite (the whole of
one is millions of clocks longer than a trace can be mined over), recorded in
`quality.md`; `CAPTURE_OPTS="--cocotb-tests ..."` and the other `--cocotb-*`
options change it, and `CAPTURE_OPTS=--in-system` adds, for any block
pmic_top instances, a trace of each instance in the real system
(`../tools/trace_mining/README.md`). The gate runs each module's whole
suite with its checker bound: `tb_host_if` for `reg_file` and `spi_slave`
(the build binds both checkers), and for `pmic_top`, whose own target
`tb_top` binds none, `tb_top_cocotb`, whose build binds `pmic_top_sva` - the
step picks it itself, as `CLOSE_TARGET=tb_top_cocotb` does for the other
steps (`pmic_top_sva`'s covers decide that suite's verdict). A gate run on
pmic_top runs the suite at least twice (before and after), about half an
hour each with every checker; `CHECKERS=top` in the environment builds it
with `pmic_top_sva` alone, about ten times faster, and the properties are
checked the same, since they are in that checker.
Since also: a suite whose run with the unchanged checker already reads
INCONCLUSIVE - a zero-hit cover of another block's checker the build binds,
as `tb_host_if`'s input_debounce covers - is measured against as it is: the
run after may read INCONCLUSIVE too, and each new property's own cover, and
every cover of the module's checker hit before, are checked one by one.

`make mine_traces_recheck` runs the gate again on the kept answer, with no
AI. The step refuses a contract not extracted at HEAD, and candidates mined
before the module's RTL file or checker last changed. Every run is kept in
`evidence/ai_runs/` with a row in its ledger.

```
make contract                                   the contracts, at HEAD
make mine MODULE=pgood_gen                      the candidates, anomalies and quality report, in build/trace_mining/pgood_gen/
make mine MODULE=pgood_gen CAPTURE_OPTS="--rounds 4"   fewer capture rounds
make mine_traces MODULE=pgood_gen DRY=1         write the prompt, the command and the settings, call nothing
make mine_traces MODULE=pgood_gen MUTANTS=1     the verdicts and properties; the gate decides; the survivors rerun
make mine_traces_show MODULE=pgood_gen          the verdict table, the notes, the new section
make mine_traces_promote MODULE=pgood_gen       copy into sva/
```

Every step is run a module at a time (`MODULE=`) and added to that module's
record, `evidence/mutation/<module>.json` and `.md` - the mutants the agent
wrote and the proposals the gate rejected, each mutant's outcome in every
run, each judgement, each decision. Running a step again adds to the record;
nothing in it is replaced (`../tools/mutation/README.md`).

## Writing mutants

A mutant is the design with one small fault put in on purpose
(`tools/mutation`). The mechanical operators make the faults that are one
token wide - a `<` for a `<=`, a constant off by one, a line deleted - 3,274
of them. What they cannot make is a fault that needs to know what the module
is for:

- a snapshot taken at the end of a transaction instead of its start;
- a write-reject rule that lets one register through;
- a count that saturates one early in one mode only;
- an aborted SPI transaction that leaves a half-written byte behind.

Those are the agent's to write (`tasks/write_mutants/TASK.md`). It reads one
module at a time and returns faults as data: the lines to replace, the lines
to put there, what the fault is, and what changes at the ports. Most are
asked for where the design-aware faults are - 40 for `reg_file`, 30 for
`spi_slave`, 15 for `pmic_top`, 12 for `supervisor`, 6 for each small module
(`COUNT=` changes that). At most 20 are asked for in one request; a module
asked for more gets several, each shown what the earlier ones produced.
Running it again for a module adds to what is there in the same way: the
agent is shown the mutants already written and asked for different ones. It is also shown every proposal the gate has already refused
for the module, with the check it failed, so a second run does not spend
itself on the same refused idea.

The agent only proposes. `scripts/write_mutants.py` puts every proposal
through a gate, and stores only what passes:

1. the lines it replaces are in the file, at one place;
2. it changes at most 6 lines, inside the module's body - not its ports or
   parameters;
3. it changes the code, not only comments or spacing;
4. it is not a mutant a mechanical operator already makes, nor one already
   stored;
5. it is legal code and `make lint` accepts it - so only a test can catch it.

What passes is added to `mutants/<module>.json`. From there `make mutate`
runs it beside the mechanical mutants, as operator `AIM`: the same lint
screen, the same testbench, the same score. Every rejected proposal is
listed in the run record with the check it failed.

What the gate does not decide is whether a mutant is a *good* one - a fault
worth testing for. That is the designer's reading: `make mutants MODULE=m
OPERATORS=AIM` lists them, the file holds each one's lines, and
`make drop IDS=<id>,<id> WHY="the reason"` withdraws the ones that are not a
fault a designer could make, or that an operator already makes in another
spelling. A withdrawn mutant is no longer run and leaves the score; it stays
in the module's record with the reason, and the agent is shown it and does
not write it again. Commit the rest. Once committed, the set is fixed - a mutation run uses the
file, never the agent, so it gives the same result every time.

```
make ai_mutants DRY=1                  write the prompts, call nothing
make ai_mutants MODULE=reg_file        one module
make ai_mutants                        every module
make mutants OPERATORS=AIM             list what is stored
make mutants_check OPERATORS=AIM       lint-screen them again (after an RTL change)
make mutate OPERATORS=AIM              simulate only them
```

A stored mutant is found by the text of the lines it replaces, so it follows
those lines when the file above them changes. If the lines themselves change,
it can no longer be placed: `make mutants` and the mutation report name it as
left out, and it needs writing again.

## Judging mutants

The agent's job here is one question per mutant, answered from the RTL
(`tasks/triage_mutants/TASK.md`): can this edit change the module's behaviour
at its ports?

- **plausible** - it can, or the agent is not certain it cannot.
- **equivalent** - it cannot: unreachable code, a value nobody reads, two
  forms that are the same under an invariant. The agent must give the
  specific argument, and only a high-confidence verdict counts.

It can be asked at two points.

**After the tests - recommended.** Run the mutation tests first; they need no
AI. Then have the agent judge only the survivors: each is a real gap in the
verification (plausible) or harmless (equivalent).

```
make mutate MODULE=m        simulate the module's mutants - no AI
make judge MODULE=m         the agent judges its undecided survivors
```

**Before the tests.** The agent judges every mutant that passes lint, and the
mutation run can skip the ones it called equivalent.

```
make triage                 the agent judges every mutant that passes lint
make mutate TRIAGE=build/mutation/triage.json
```

Why after is better: the agent can only ever remove the mutants that change
nothing, and those are few. The plausible ones - most of them - have to be
simulated either way, so judging first saves little simulation and costs
several times the requests (roughly 2,800 mutants pass lint, against a few
hundred survivors).

What keeps either order honest:

- **The agent cannot change anything.** Its only tools are Read, Grep and
  Glob (`--tools`); every edit, command and network request is denied
  (`scripts/settings_readonly.json`, `--permission-mode dontAsk`), and no MCP
  server is loaded. Its answer comes back as structured data against
  `tasks/triage_mutants/schema.json`, not as files it writes.
- **It does not see the tests.** `tb/`, `sva/` and `sim/` are unreadable to
  it, so the verdict is about the design, not about what the tests catch.
- **Every answer is checked.** A verdict for exactly the mutants asked about,
  no others; a malformed answer is asked again once, then those mutants are
  left unjudged - and an unjudged mutant counts as plausible.
- **A verdict given before the tests is audited by them.** An equivalent
  mutant can never be killed, so `make mutate TRIAGE=...` simulates the ones
  the agent called equivalent too (`AUDIT=all`, the default) and reports each
  one a test kills as a **triage error**, with the agent's reason beside it.
  A verdict given after the tests is an opinion in the module's record; the
  designer's decision is recorded beside it (`make decide`).
- **The record is complete.** Each run's folder holds the exact command, every
  prompt sent and every raw response.

## Setting up

Everything the deterministic tools need is already what `sim/` needs. The AI
steps need one more thing, Claude Code, on the machine that runs them.

```
make setup_check            says what is installed and how to get what is not
```

To install Claude Code (Linux, or inside WSL on Windows - not from
PowerShell):

```
curl -fsSL https://claude.ai/install.sh | bash
```

Open a new terminal, then `claude --version` should print a version. Run
`claude` once in the repository and follow the browser prompt to log in with
the subscription account; a Pro plan or higher is needed, and no API key
(`echo $ANTHROPIC_API_KEY` should print nothing - with a key set, requests
are billed to it instead of the plan). `claude doctor` reports on the
installation if something is off.

If `claude` stops with "Unable to connect to Anthropic services", the machine
cannot reach `api.anthropic.com` or `platform.claude.com`. Test from the same
terminal with `curl -I https://api.anthropic.com`; under WSL the usual causes
are a VPN, a proxy that needs `HTTPS_PROXY` set, or a DNS server in
`/etc/resolv.conf` that does not answer.

Then check that the agent is ready for these tasks:

```
make ai_check
```

It sends one small request with the same command and permission settings as
the real tasks, and checks that the answer comes back in the tasks' form,
that the RTL can be read, and that the testbenches can be neither opened nor
searched. Every line should read `ok`.

Before the first real run, see exactly what would be sent:

```
make ai_mutants DRY=1       writes the prompts and the command, calls nothing
make judge DRY=1
```

## How much it uses, and which model

A request carries the task instructions, the list of mutants and whatever
RTL the agent reads - the module's file and the package. Rough sizes: the
first row is scaled from two trial requests made while the script was built,
their output discarded (4 mutants for `hiccup_timer`:
29 thousand tokens in, 3 thousand out, 40 seconds; 12 for `reg_file`: 45
thousand in, 12 thousand out, two minutes); the other two are estimated from
the file sizes, not measured:

| | Requests | Input | Output |
|---|---:|---:|---:|
| `make ai_mutants`, every module | about 20 | about 0.7 million tokens | about 0.2 million |
| `make judge`, a few hundred survivors | 10 to 20 | about 0.6 million tokens | about 30 thousand |
| `make triage`, every mutant | about 80 | about 2.5 million tokens | about 250 thousand |

On a subscription this counts against the plan's usage limits, not a bill.
If a limit stops `make judge` or `make triage`, `RESUME=` continues it without
repeating what is done. `make ai_mutants` stores each module's mutants as it
goes; after a stop, run it again with `MODULE=` naming the modules left.

Every AI step runs on the model and reasoning effort set by `MODEL=` and
`EFFORT=`. The default is `MODEL=sonnet EFFORT=medium`. Both are passed to the
agent as given: a model alias (`opus`, `sonnet`, `fable`), and `low`,
`medium`, `high`, `xhigh` or `max`. The model each run really used is read
from its responses and written into the module's record.

One trial request per model, six mutants for `strike_counter` at medium
effort, output discarded:

| Model | Accepted by the gate | Then killed by a named assertion | Tokens in / out | Time |
|---|---:|---:|---:|---:|
| `opus` | 4 of 6 | 4 of 4 | 21 thousand / 3 thousand | 35 s |
| `sonnet` | 6 of 6 | 5 of 6, one survived | 36 thousand / 4 thousand | 28 s |

Both wrote faults that need the design's meaning, and `sonnet` costs half of
`opus` per token against a plan's limits, so it is the default. Running
`opus` at high effort until a batch accepted nothing used up a week's limit
on four modules; `pmic_top` alone took over 20 batches without reaching zero.
For a `make judge` where calling a real gap "equivalent" is the costly
mistake, `MODEL=opus` is the careful choice.

## Layout

| Path | What it holds |
|---|---|
| `tasks/write_mutants/TASK.md` | the instructions for writing mutants |
| `tasks/write_mutants/schema.json` | the shape of a proposed mutant |
| `scripts/write_mutants.py` | asks for mutants a module at a time through `claude -p`, gates every proposal, stores what passes, writes the run record |
| `mutants/<module>.json` | the accepted AI-written mutants - committed, and what `make mutate` runs |
| `tasks/check_agent/` | the small request `make ai_check` sends |
| `scripts/check_agent.py` | the readiness check |
| `tasks/triage_mutants/TASK.md` | the instructions for judging mutants |
| `tasks/triage_mutants/schema.json` | the shape its answer must have |
| `scripts/triage_mutants.py` | the runner for both orders: selects the mutants, sends them a module chunk at a time through `claude -p`, checks each answer, writes the verdicts and the run record |
| `scripts/settings_readonly.json` | the permission settings for a read-only task |
| `tasks/shadow_model/` | the instructions, rules and answer schema for writing a shadow model |
| `scripts/shadow_model.py` | the shadow-model runner: asks for the model, gates it, runs the differential harness (`../tools/shadow/`), asks again with the divergences, writes the run record |
| `tasks/mine_traces/` | the instructions, rules and answer schema for judging trace-mined candidates |
| `scripts/mine_traces.py` | the trace-mining judge: asks for a verdict on every candidate, renders and gates the intended properties, reruns the surviving mutants, writes the run record |

A run's record is written to `build/ai_runs/<date>_<time>_<task>/`. Every
real run is also kept as evidence: its record is copied to
`evidence/ai_runs/`, a row is added to the ledger there, and what it produced
is added to the module records in `evidence/mutation/`. `RECORD=0` leaves a
run out of all three - for trying the tools.

## Running it

On the designer's machine, with Claude Code installed and logged in:

```
make ai_mutants                          write and gate the design-aware mutants
make mutants_check                       every mutant, mechanical and AI-written, is legal
make mutate                              simulate them all - no AI
make judge DRY=1                         write the prompts, call nothing
make judge MODULE=supervisor             the module's undecided survivors
make judge RESUME=build/ai_runs/<run>    continue a run a usage limit stopped
make decide IDS=<id> AS=equivalent WHY="the reason"
make triage MODULE=supervisor            the before-the-tests order, one module
```

`MODEL=` and `EFFORT=` set the agent's model and reasoning effort (default
`sonnet`, `medium`); the models actually used are read from the responses and
written into the run record.

## Planned tasks

| Task | The agent's job | Gate |
|---|---|---|
| `kill_mutants` | write the property or test that kills a surviving mutant | the mutant is killed and the real RTL still passes |
| `close_coverage` | read the coverage holes and write tests or constraints to reach them | the bins are hit, and no existing test breaks |
