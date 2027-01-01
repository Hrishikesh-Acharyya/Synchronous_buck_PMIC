# tools/mutation

Mutation testing: how much of the RTL's behaviour the verification actually
checks. Each mutant is one small edit to one RTL file - the kind of slip a
designer makes. If the module's testbench and bound checker still pass with
the edit in place, that behaviour is not being checked, or the edit changed
nothing.

| File | What it is |
|---|---|
| `mutants.py` | Finds the mutation sites and makes the mutants. The operators are in `OPERATORS.md`. |
| `run_mutation.py` | Runs the mutants and writes the report. |
| `record.py` | Keeps each module's mutation record: every step run on it, every mutant's outcome in every run. |
| `slices.py` | The named fast slices of the cocotb suites, for a two-pass run (below). |
| `OPERATORS.md` | The operators, where they apply, and what each outcome means. |

## How a run works

1. Every mutant of the selected modules is listed (3,274 across 17 modules
   and the package at the time of writing, from 26 operators), together with
   the mutants the AI step has written (operator AIM - see "With the AI").
2. `make lint` and each `sim/` target the run will use are run once on the
   unmutated RTL. A failure there stops the run: mutation results on a
   failing baseline mean nothing.
3. For each mutant, in parallel:
   - the RTL tree is copied to a scratch folder and the one edit made there -
     the real `rtl-systemverilog/` is never written. The scratch copies and
     their builds go under `~/build/sync_buck/mutation/<run>/`, beside the
     `sim/` builds and outside the repository: a Verilator build writes
     hundreds of small files, which is slow on a Windows mount;
   - `make lint` screens the copy, in a fraction of a second; a mutant it
     rejects is caught already and is not simulated (about one in seven);
   - the module's own testbench runs against the copy, through the existing
     `sim/` target with `SV_DIR=` pointing at it and its own build folder;
   - the outcome is read from the run's `result.tsv` and logs. For a killed
     mutant, what killed it is read too: the assertions that fired, the
     cocotb tests that failed, the testbench checks that failed;
   - the outcome is appended to `build/mutation/<run>/progress.jsonl` at
     once, so nothing finished is ever lost.
4. `report.txt` and `results.json` are written to `build/mutation/<run>/`,
   and the run is added to the record of every module it touched (below).

## One module at a time, one record per module

The work goes module by module, and each module has one record that
everything is added to: `evidence/mutation/<module>.json`, with
`<module>.md` beside it - the same record written out to be read. Nothing in
a record is ever replaced:

- `make ai_mutants MODULE=m` adds the mutants the agent wrote, and every
  proposal the gate rejected with the check it failed. Run it again and the
  second run's are added beside the first's;
- `make mutate MODULE=m` adds each mutant's outcome. Run it again - after a
  checker is strengthened, say - and each mutant has two outcomes, oldest
  first;
- `make judge MODULE=m` adds the agent's judgement to each survivor you have
  not decided. Run again, it adds a second judgement;
- `make decide` adds your own decision on a survivor, with its reason.

The record's **Now** section is the present state - each mutant's newest
outcome, and the score over those. Its **History** lists every step in
order, with its date, commit and result, so every earlier score is there
too. A mutant is known by what it is (its operator and the line before and
after), not by its line number, so its history follows it when lines above
it move. If the RTL changes so that a mutant is no longer made, it is kept
and marked retired, out of the present score.

```
make ai_check                            # once: the agent is installed, logged in, read-only
make ai_mutants MODULE=fault_cause       # the agent writes design-aware mutants; again for more
make mutants MODULE=fault_cause OPERATORS=AIM    # read what it wrote
make drop IDS=fault_cause.88.AIM.4 WHY="STK already makes this"   # withdraw the weak ones
make mutants_check MODULE=fault_cause    # every mutant is legal code
make mutate MODULE=fault_cause           # run them
make status MODULE=fault_cause           # the score, and the survivors still open
make judge MODULE=fault_cause            # the agent's opinion on each open survivor
make decide IDS=fault_cause.88.CTD.1 AS=equivalent WHY="the term is implied by the state"
make decide IDS=fault_cause.92.SDL.1 AS=gap WHY="the clear on re-entry is not checked"
#   ... add the property or test that closes the gap, then:
make mutate IDS=fault_cause.92.SDL.1     # killed now - added to that mutant's history
```

`AS=` is `equivalent` (the edit changes nothing that can be observed),
`accepted` (a real difference left open on purpose) or `gap` (real, still to
be closed). `evidence/mutation/README.md` shows every module's present state
in one table. Commit the records as you go.

`RECORD=0` on any of these leaves a run out of the records - for trying the
tools, not for testing the design. A run that is stopped is recorded when it
is continued and finishes.

## A run of hours

A full run is 3,274 mutants and takes hours, so it is built to be stopped
and to fail safely:

- **Stop and continue.** Ctrl-C, a closed terminal or a kill stops it
  cleanly: running simulations are ended, and the last line printed is the
  command that continues it - `make mutate RESUME=build/mutation/<run>`. A
  continued run keeps its own selection and seed, repeats nothing, and
  refuses to continue if the RTL, checkers or testbenches have changed since.
- **A hung simulation cannot stall it.** Each simulation runs in its own
  process group and has a time limit of ten times its testbench's unmutated
  run (two minutes at least). At the limit the whole group is killed and the
  mutant is recorded as `timeout`.
- **A crash is not a kill.** The report's WHAT KILLED THEM section counts the
  kills by what failed. A run that ended FAIL with no assertion, test or
  check named in its log is listed by name, to be looked at.
- **A failure of the tool is not a result.** If the tool itself fails on a
  mutant - the disk is full, a file cannot be copied - that mutant is
  recorded as `error`, left out of the score and listed, to be run again
  with `IDS=`.
- Every five minutes it prints the time gone and an estimate of the time
  left.

For scale: on a 4-core machine the host_if suite takes about 25 seconds a
mutant and the integration testbench about two minutes, four at a time -
roughly five hours for everything, as an estimate from short runs. `JOBS=` defaults to every core.

The random tests inside a suite - the host_if suite's random walk - run with
one fixed seed (`SEED=`, default 1), the same for the baseline and every
mutant. A mutant's outcome is therefore the same every time it is run.

## Which testbench tests which module

| Module | Target |
|---|---|
| every module with a unit testbench | `tb_<module>` |
| `reg_file`, `spi_slave` | `tb_host_if`, the host-interface cocotb suite |
| `pmic_top`, and the package's functions | `tb_top`, the integration testbench |

A mutant is run only against its own module's testbench, not the whole
regression, so the score measures each unit's own verification.

## Two passes: a fast slice first

The cocotb suites are long: the host_if suite (`reg_file`, `spi_slave`) runs
for 15 to 20 minutes unmutated, the whole-supervisor suite (`pmic_top` with
`TARGET=tb_top_cocotb`) for over an hour on a loaded machine. Most mutants
fail within the first few tests that touch the edited code, but cocotb runs
every test of the suite whatever fails, so a one-pass run spends hours on
mutants that were dead in the first minute. `TWO_PASS=1` splits the run:

1. **Pass 1** runs every mutant on its suite's **fast slice**: a named,
   fixed list of the suite's own tests and a shorter random walk
   (`slices.py`; `python3 tools/mutation/slices.py --list` shows them). A
   mutant the slice kills is recorded as killed, with the assertions and
   tests that failed, as in any run.
2. **Pass 2** runs every mutant the slice did not kill - it survived, timed
   out, was caught only by a lost cover (the slice hits fewer covers than
   the suite), was killed with no failing check named in the log, or was
   killed only by the short random walk's closing checks (below) - again
   on the **whole suite**, and only that outcome is recorded. Every survivor
   in the record was therefore judged on the whole suite.

A target with no slice (a unit testbench, or `tb_top_notel`) runs whole in
pass 1. The lint screen comes before either pass, as always.

**Why a kill on the slice is a kill.** A slice changes which tests run, never
a test:

- each test in it is the suite's own test function, with the same seed, run
  in the suite's own order;
- cocotb (1.9) reseeds Python's random generator at the start of every test
  from the run's seed and the test's own name, so a test draws the same
  values whichever tests ran before it;
- every test starts from its suite's common start - idle inputs and a reset
  (`start_test()` for host_if, `board.start()` for pmic_top). The suite's
  first test is always in the slice, because pmic_top's first test also
  runs the once-per-simulation power-on;
- `random_walk`, the one test that draws random values, is run with fewer
  events; its events are the whole suite's walk's first events (checked:
  the first 40 events of `host_if_fast`'s walk are the first 40 of the
  400-event walk, line for line), with the same scoreboard every 10
  events and a closing scoreboard. Checked again on 2026-12-23 from the
  unmutated logs: the 40 event lines of the slice's walk equal the whole
  walk's first 40, and `top_fast`'s 4 events (applied event and the board
  after it) equal the first 4 of the 12-event walk. A failure inside the
  short walk's events is therefore the whole walk's failure too: the same
  events, on the same state, with the same check after each one;
- a failure in the short walk's **closing** checks is not known to be: after
  its last event the short walk reads the scoreboard once more (host_if) and
  counts the SVA failures, on a state the whole walk passes through without
  stopping. (An assertion that fired during the events would fail the whole
  walk too - the SVA count only grows - but the simulator's lines are not in
  order with cocotb's in the log, so the tool does not tell that case apart
  and treats every closing failure alike.) A kill whose only failing test is
  the short walk, failing after its last event (its log line
  `random_walk: events drawn per kind` comes before the failure), is
  therefore not taken as a kill: it is
  provisional and run on the whole suite in pass 2. Such a kill keeps the
  walk under `"past_cut"` in `killed_by`, and `"slice_only": true`;
- the slice is run on the unmutated RTL first and must pass, as every
  target must, so a test that fails on a mutant fails because of the edit.

So a pass-1 kill is the mutated design failing a check of the module's own
suite that the unmutated design passes. What the record cannot say is that
the *whole* suite run would list the same failing tests - it would list more.

One assumption is left, and it is the suite's, not the slice's: that a test
starts from the same state whichever tests ran before it. Every test resets
the DUT, so this holds for the design - but a mutant that breaks the reset
itself (`CSK` on `if (!rst_n)`, a deleted reset assignment) can carry state
from one test into the next, and the slice's tests have fewer tests before
them than in the suite. Such a mutant could fail a slice test that would pass
in the suite. In the comparison below every such mutant (`261.BDL.1`,
`261.UOD.1`, `263.SDL.1`, `264.SDL.1`, `428.CSK.1`) got the same outcome
both ways; a reset mutant that a later audit doubts can be rerun on the
whole suite alone (`IDS=` without `TWO_PASS`).
Each outcome says which pass decided it: `"pass": "screen"` (make lint, no
simulation), `"slice"` (pass 1) or `"full"` (the whole suite: pass 2, or a
target with no slice), in `results.json`, `progress.jsonl` and the module
record; a pass-2 outcome also keeps `"slice_status"`, what the slice said.
The run's record and report name the slice and its hash.

**Time limits and covers per pass.** Each pass has its own unmutated
baseline - the slice's and the whole suite's - and each mutant's time limit
and cover comparison use the baseline of the pass it is run in. The whole
suite's baseline is run only when pass 2 has something to run.

**Stop and continue.** `RESUME=` works across both passes: pass 1's
undecided outcomes are kept in `progress.jsonl` as provisional lines, so a
continued run skips what pass 1 has done and goes on with pass 1, or with
pass 2 for what is left. It refuses to continue if a slice has changed
since the run began (each slice's hash is kept in the run's first line).

**How the slices were chosen.** From the module records and the newest
whole-suite run: every mutant a test of the present suite has killed, with
the tests that failed on it. A greedy cover then took, one at a time, the
test that kills the most mutants not yet killed per second of its run. The
reasons are written beside each slice in `slices.py`; change a slice there
(a new name for a different list) and every later record names the one it
used. That is how `host_if_fast` was chosen. The whole-supervisor suite's
records hold too few whole-suite kills for a cover of their own, so
`top_fast` keeps every test of that suite that took 30 s or less in the
unmutated run (5141 s for all 80 tests), `power_up_to_run_and_pgood`, and
three tests the recorded kills favour, with `random_walk` cut to its first 4 of 12 events:
25 of 80 tests, about 12% of the suite's time (the slice ran in 673 s
unmutated).

## Ending a suite at its first failing test

cocotb runs every test of a suite whatever fails, so a mutant that is dead in
its first test still costs the whole suite's time, in either pass.
`FIRST_FAIL=1` (`--first-fail`) ends each run of a cocotb suite at the first
test that fails: the runner reads the suite's log as it grows (the
simulator and cocotb are run line-buffered so the log is in order) and
stops the simulation at the first `<test> failed` line. The mutant is
killed, and its record names that one test and the assertions that fired up
to it, not every test that would have failed; the run's record says
`first_fail`.

The kill is the same kill: a test of the suite failed, as it would have in
the full run, which would only have gone on to list more. On a slice, a
failure of the short walk after its last event (above) does not end the
run - the next failing test does, or the run ends by itself and the usual
rules decide. A mutant that survives runs the whole suite (or slice) as
before, so survivors, timeouts and lost covers are found exactly as without
it. Baselines and the unit testbenches always run whole. It works with or
without `TWO_PASS=1`.

**Determinism.** Unchanged: the seed is fixed, the slice is fixed, so a
two-pass run gives the same outcome every time. A two-pass run and a
one-pass run give the same status for every mutant except a mutant the
slice kills and the whole suite would not - which would mean a test that
passes in the whole suite fails when run with fewer tests before it, a
fault of the suite to fix, not a result. Compared on mutants of the
2026-12-21 whole-suite run of `spi_slave`, every two-pass outcome was the
same (see the time estimates below): 22 mutants (15 killed, 5 survived,
2 lint), 10 of them also with `FIRST_FAIL=1`, every outcome equal to the
whole suite's.

**Time.** Measured per mutant, one job, on spi_slave (the host_if suite):

| | earlier runs (whole baseline 861-929 s) | beside another long simulation (1596 s) |
|---|---|---|
| pass 1, slice, killed | 110 s | 147 s |
| pass 1, slice, killed, `FIRST_FAIL=1` | - | 37 s mean, 8 s median |
| pass 1, slice, survived | 120 s | 231 s |
| pass 2, whole suite, survived | 930 s | 1550 s |
| baselines: slice / whole suite | 119 s / 861 s | 216 s / 1596 s |

A one-pass run of the whole suite took, in the 2026-12-21 run, about 0.27 of
a survivor's time for a killed mutant (735 s against 2706 s, on a loaded
machine): about 250 s at the speeds of the first column. The time a run
takes then follows from its outcomes. What pass 2 gets is the survivors and
covers of the newest records plus the kills the slice may miss - recorded
kills whose failing tests are all outside the slice (spi_slave 10 of 564,
reg_file 83 of 1368). Estimated in job-hours at the first column's speeds,
and in hours at `JOBS=2` (half that; about 1.7 times longer when the machine
is shared):

| module (mutants) | one pass | two-pass | two-pass, `FIRST_FAIL=1` |
|---|---|---|---|
| spi_slave (657) | 50 h - 25 h at `JOBS=2` | 29 h - 15 h | 17 h - 8 h |
| reg_file (1705) | 123 h - 61 h | 75 h - 38 h | 42 h - 21 h |
| pmic_top (533, `tb_top_cocotb`) | see below | | |

pmic_top's whole cocotb suite takes 5141 s unmutated and `top_fast` 673 s; a
slice kill took 760-880 s in a trial (the slice runs whole), a whole-suite
survivor about as long as the baseline. Its records hold too few kills by
this suite to say how many the slice will miss: 68 of the 138 recorded kills
with a failing cocotb test fail a `top_fast` test. Pass 1 is about 100
job-hours (about 40 with `FIRST_FAIL=1`, taking a kill as a third of the
slice); pass 2 is 1.4 job-hours a mutant, so between about 55 job-hours (the
38 survivors and covers alone) and 400 (if half the kills are missed). Run a
sample first (`SAMPLE=40 TWO_PASS=1 FIRST_FAIL=1`) to see how many reach
pass 2 before the whole module.

**The baseline's time limit.** Before any mutant, the runner runs each
target (and, with `TWO_PASS=1`, each slice) once on the unmutated RTL, and a
baseline that does not finish in time stops the whole run as a failed
baseline. That limit is 3600 s by default, and pmic_top's whole
`tb_top_cocotb` suite takes 5100-8700 s unmutated (longer on a loaded
machine), so a pmic_top run that needs the whole suite - one pass, or pass 2
of a two-pass run - cannot start under it. `BASELINE_TIMEOUT=<seconds>`
(`--baseline-timeout`) sets the limit; empty keeps 3600 s. The mutants' own
limits are unchanged: `--timeout-factor` (10) times the baseline of the same
target and slice, at least 120 s.

```
make mutate MODULE=pmic_top TARGET=tb_top_cocotb TWO_PASS=1 FIRST_FAIL=1 BASELINE_TIMEOUT=14400
```

**Running it by hand.** `slices.py NAME` prints the `sim/` make variables
that run a slice (`TESTCASE=` for cocotb, and the shorter walk), so a slice
can be run on its own:

```
make -C ../sim tb_host_if $(python3 tools/mutation/slices.py host_if_fast)
```

## Commands

From `verif_automation/`:

```
make mutants MODULE=input_debounce              # list, no simulation
make mutants_check                              # lint-screen all, no simulation - a few minutes
make mutate MODULE=input_debounce               # one module, a minute or two
make mutate SAMPLE=50                           # a random 50 of all mutants
make mutate RESUME=build/mutation/<run>         # continue a run that was stopped
make mutate IDS=reg_file.554.TRN.1 SIM_ARGS="HOSTIF_EVENTS=4000"
                                                # re-run survivors against a longer random walk
make mutate MODULE=spi_slave TWO_PASS=1 JOBS=2  # a fast slice first, the whole suite for the rest
make mutate MODULE=spi_slave TWO_PASS=1 FIRST_FAIL=1 JOBS=2
                                                # the same, each suite stopped at its first failing test
make mutate MODULE=pmic_top TARGET=tb_top_cocotb TWO_PASS=1
                                                # (note: its whole-suite baseline runs past the default
                                                # 3600 s limit - add BASELINE_TIMEOUT=14400, see above)
make mutate RESUME=build/mutation/<run>         # continues a two-pass run too, in whichever pass
```

`JOBS=` sets the parallel runs (default: every core). Each run builds its own
Verilator model, so the first minutes are mostly compiling. The host_if suite
takes about a minute per mutant and covers `reg_file` and `spi_slave`, which
hold over half of all mutants (1,764 of 3,274) - they dominate a full run.

## What survives on purpose

One class of survivor comes from the simulator, not from the checkers:
Verilator is a two-state simulator and starts every register at 0. A mutant
that removes a reset to 0, or never takes the reset branch, behaves the same
unless the reset is applied again later with the register away from 0.
Decide each as `gap` and add a mid-run reset to the testbench, or as
`accepted` with that reason.

## With the AI

Before a run, `make ai_mutants` has an AI agent write the mutants the
operators cannot: faults that need the design's meaning. The agent only
proposes; a deterministic gate decides what is stored in `../../ai/mutants/`,
and this runner loads what is there as operator AIM - listed, screened,
simulated and scored exactly like the rest (`OPERATORS=AIM` selects them).
Each is kept as the lines it replaces and the lines it puts there, so it is
found again when the file's line numbers move. If the lines themselves have
changed, the mutant can no longer be placed: it is left out, and the list and
the report say so by name.

After a run, `make judge` (see `../../ai/README.md`) has an AI agent judge
each survivor in the records that you have not decided: a real gap, or an
edit that changes nothing. This is the recommended order - the agent sees
only the mutants that need a judgement. Its judgement is an opinion added to
the record; the decision is yours (`make decide`).

The other order is possible too. `make triage` has the agent judge every
mutant before simulation, and `make mutate TRIAGE=build/mutation/triage.json`
then uses those verdicts. With `AUDIT=all`, the default, every mutant is
still simulated, and the report's AI TRIAGE section lists each mutant the
agent called equivalent that a test killed - a triage error. With a smaller
`AUDIT=`, the unaudited ones are not simulated and are left out of the score
(`ai_equiv`). The agent's reason is printed beside every survivor.

## Reading the result

A run gives a score and a list. The score is the share of mutants the
verification caught; the list is every survivor, with its line before and
after the edit. A survivor is one of two things, and the tool does not say
which:

- a **gap**: the edit changed the design's behaviour and nothing noticed.
  Closed by adding the property or test that notices, then re-running that
  mutant (`IDS=`) to see it killed;
- an **equivalent mutant**: the edit changed nothing that can be observed -
  unreachable code, a redundant condition. Closed by recording why.

A survivor that hits fewer SVA covers than the unmutated run is marked: the
edit took a scenario away, which usually means it is not equivalent.

## What score to aim for

Not 100%. Some mutants change nothing that can be observed - the edited code
never runs, or the two forms are the same under an invariant of the module -
and no test can ever kill those. A raw score of 100% would mean a test had
been bent to fail on a design that still works.

The aim is **no unexplained survivor**. Every survivor ends as one of:

1. **killed** - a property or test was added or strengthened, and the mutant
   re-run with `IDS=` now dies. This is a gap closed;
2. **equivalent** - with the reason written down: which line never runs, or
   which invariant makes the two forms the same;
3. **accepted** - a real difference that the verification leaves open on
   purpose, with the reason: behaviour outside the conditions the module's
   header allows, say.

What to read besides the total:

- **the score per module**, not only overall. A unit-tested module should
  end in the high nineties, its remainder all in group 2. `pmic_top` is
  tested through the integration testbench alone and will sit lower;
- **CAUGHT ONLY BY A LOST COVER** - counted as caught, but no check failed:
  the behaviour is observed, not checked. Treat each as a survivor;
- **the AIM row** - the AI-written mutants are the faults a designer would
  really make. A survivor there is the first to look at;
- **WHAT KILLED THEM** - a module whose kills come from tests and never from
  its bound checker has a checker that states little.

Do not raise the score by removing mutants or operators. A first run in the
eighties is normal; the work that follows is the result, not the number.

## What it does not do

- It does not decide whether a survivor is a real gap or an equivalent
  mutant. That judgement is a later step.
- It does not write or change any checker or test.
- It does not call the AI. The AI-written mutants it runs are a file in the
  repository, the same on every run.
