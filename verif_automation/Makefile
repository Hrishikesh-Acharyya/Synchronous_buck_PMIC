#
# Filename:         Makefile
#
# File Description: Commands for verif_automation/: the deterministic tools in
#                   tools/ and, later, the AI-assisted runs in ai/. Kept apart
#                   from sim/Makefile, which runs the verification suites;
#                   nothing here is part of CI.
#
#                   Run from this folder:  make help
#
# Global variables: PYTHON, SV_LINT, CONTRACT, MUTATION, EVIDENCE, RULES, FILES,
#                   MODULE, OPERATORS, SAMPLE, SEED, JOBS, IDS, SIM_ARGS, TWO_PASS, SLICE, FIRST_FAIL,
#                   BASELINE_TIMEOUT,
#                   TRIAGE, AUDIT, CHUNK, MODEL, EFFORT, RESUME, DRY, COUNT,
#                   RECORD, AS, WHY, SEEDS, CYCLES, SHADOW, MINE_OPTS, MUTANTS - see below
#                   STRICT, FAST, TRACE_RECORD - for the traceability targets,
#                   see trace_matrix and trace_check below

# PYTHON: the interpreter for the tools (standard library only)
PYTHON   ?= python3
# SV_LINT: the house-style linter
SV_LINT  := tools/lint/sv_lint.py
# CONTRACT: the contract extractor
CONTRACT := tools/contract/extract_contract.py
# MUTATION: the mutation runner
MUTATION := tools/mutation/run_mutation.py
# EVIDENCE: where dated results are saved
EVIDENCE := evidence
# RULES / FILES: optional - a comma-separated rule subset, and files or
#                folders to lint, written from the repository root
RULES    ?=
FILES    ?=
# MODULE / OPERATORS / SAMPLE / SEED / JOBS: optional mutation selectors -
#            comma-separated modules and operators (tools/mutation/OPERATORS.md),
#            a random sample size and its seed, and parallel jobs (default: cores)
MODULE    ?=
OPERATORS ?=
SAMPLE    ?=
SEED      ?= 1
JOBS      ?=
# IDS / SIM_ARGS: optional - particular mutants by id (to re-run survivors),
#                 and extra make variables for the sim/ target, such as
#                 SIM_ARGS="HOSTIF_EVENTS=4000" for a longer random walk
IDS       ?=
SIM_ARGS  ?=
# TWO_PASS / SLICE: optional - TWO_PASS=1 runs every mutant first on its
#                 suite's fast slice (tools/mutation/slices.py) and only the
#                 ones the slice does not kill on the whole suite; SLICE=
#                 names the slices to use instead of each suite's default
TWO_PASS  ?=
SLICE     ?=
# FIRST_FAIL: optional - FIRST_FAIL=1 ends each run of a cocotb suite at its
#                 first failing test: the mutant is killed, and named by that
#                 test and the assertions that fired before it
FIRST_FAIL ?=
# BASELINE_TIMEOUT: optional - seconds each unmutated baseline run of make
#                 mutate may take before the run stops (the runner's default,
#                 3600, when empty). pmic_top's whole tb_top_cocotb suite
#                 runs 5100-8700 s: set e.g. BASELINE_TIMEOUT=14400 for it
BASELINE_TIMEOUT ?=
# TRIAGE / AUDIT: optional - the AI triage's output (make triage writes
#                 build/mutation/triage.json), and how many of the mutants it
#                 judged equivalent are simulated anyway: all (default), a
#                 number, or 0
TRIAGE    ?=
AUDIT     ?= all
# CHUNK / MODEL / RESUME / DRY: optional AI-step settings - mutants per request
#                 (default 40), a model name passed to the agent, a stopped
#                 run's folder to continue, and DRY=1 to write the prompts
#                 and call nothing. RESUME= also continues a stopped make
#                 mutate (its folder in build/mutation/)
# MODEL / EFFORT: the agent's model and reasoning effort for every AI step -
#                  a model alias (opus, sonnet, fable) and low, medium, high,
#                  xhigh or max. The default, sonnet at medium, costs half
#                  of opus per token and wrote design-aware mutants as
#                  well in the trial in ai/README.md; MODEL=opus for a
#                  judgement that needs more care. Empty values leave the
#                  agent on its own defaults
CHUNK     ?=
MODEL     ?= sonnet
EFFORT    ?= medium
# AGENT_ARGS: the model and effort as script options
AGENT_ARGS = $(if $(MODEL),--model $(MODEL)) $(if $(EFFORT),--effort $(EFFORT))
RESUME    ?=
DRY       ?=
# COUNT: optional - how many mutants make ai_mutants asks for per module
#        (default: 40 for reg_file, 30 for spi_slave, fewer for the rest)
COUNT     ?=
# RECORD: every finished make ai_mutants, make mutate and make judge is added
#         to the record of each module it touched (evidence/mutation/
#         <module>.json and .md). RECORD=0 leaves a run out - for a trial of
#         the tools, not of the design
RECORD    ?= 1
# AS / WHY: for make decide - the decision (equivalent, accepted or gap) and
#           its reason
AS        ?=
WHY       ?=
# RUN / APPROVE_EDITS: for the gap-closure steps - a scratch run's name (default:
#           the newest for the module), and APPROVE_EDITS=1 to let make
#           close_promote also apply the agent's edits to an existing checker
RUN       ?=
APPROVE_EDITS ?=
# FROM: for make close_load - a closure run's folder in evidence/ai_runs/
FROM      ?=
# SEEDS / CYCLES: for the shadow-model steps - the differential harness's
#           seeds and clocks per seed (default: the unit's stimulus profile,
#           tools/shadow/profiles/<unit>.json, else 4 seeds x 2000 clocks)
SEEDS     ?=
CYCLES    ?=
# SHADOW_SIZE: the harness size as script options
SHADOW_SIZE = $(if $(SEEDS),--seeds $(SEEDS)) $(if $(CYCLES),--cycles $(CYCLES))
# SHADOW / MINE_OPTS / CAPTURE_OPTS: for the trace-mining steps - SHADOW=0
#           captures the module's testbench trace only, not the shadow
#           harness's stimulus; MINE_OPTS passes thresholds to the miner, e.g.
#           MINE_OPTS="--min-support 20 --max-delay 16"; CAPTURE_OPTS passes
#           the capture's saturation settings, e.g. CAPTURE_OPTS="--rounds 4
#           --patience 1", or CAPTURE_OPTS=--no-saturate for one round
#           (tools/trace_mining/README.md)
SHADOW    ?= 1
MINE_OPTS ?=
CAPTURE_OPTS ?=
# MUTANTS: for make mine_traces - MUTANTS=1 also runs the module's surviving
#           mutants (its mutation record) against the checker with the kept
#           properties, and records which they kill
#           since: MUTANTS=0 leaves them out, as an empty MUTANTS does
MUTANTS   ?=
# CLOSE_ARGS: the gap-closure settings as script options
CLOSE_ARGS = --modules $(MODULE) $(if $(RUN),--run $(RUN)) $(NO_RECORD)
# NO_RECORD: the option that leaves a run out of the records
NO_RECORD = $(if $(filter 0,$(RECORD)),--no-record)

# MUTATION_ARGS: the selectors as runner options
MUTATION_ARGS = $(if $(MODULE),--modules $(MODULE)) $(if $(OPERATORS),--operators $(OPERATORS)) \
                $(if $(SAMPLE),--sample $(SAMPLE)) --seed $(SEED) $(if $(JOBS),--jobs $(JOBS)) \
                $(if $(IDS),--ids $(IDS)) $(if $(TARGET),--target $(TARGET)) $(if $(SIM_ARGS),--sim-args "$(SIM_ARGS)") \
                $(if $(TRIAGE),--triage $(TRIAGE) --audit $(AUDIT)) $(if $(RESUME),--resume $(RESUME)) $(NO_RECORD) \
                $(if $(filter 1,$(TWO_PASS)),--two-pass) $(if $(SLICE),--slice $(SLICE)) \
                $(if $(filter 1,$(FIRST_FAIL)),--first-fail) \
                $(if $(BASELINE_TIMEOUT),--baseline-timeout $(BASELINE_TIMEOUT))

# TRIAGE_ARGS: the triage settings as script options
TRIAGE_ARGS = $(if $(MODULE),--modules $(MODULE)) $(if $(CHUNK),--chunk $(CHUNK)) $(AGENT_ARGS) \
              $(if $(RESUME),--resume $(RESUME)) $(if $(DRY),--dry-run) $(if $(JOBS),--jobs $(JOBS)) $(NO_RECORD)

.DEFAULT_GOAL := help
# WRITE_ARGS: the ai_mutants settings as script options
WRITE_ARGS = $(if $(MODULE),--modules $(MODULE)) $(if $(COUNT),--count $(COUNT)) $(AGENT_ARGS) \
             $(if $(DRY),--dry-run) $(if $(JOBS),--jobs $(JOBS)) $(NO_RECORD)

.PHONY: help lint lint_report lint_evidence contract mutants mutants_check ai_check ai_mutants triage judge \
        mutate decide drop status setup_check check_scripts \
        close_gaps close_load close_recheck close_mutate close_show close_promote \
        expand expand_load expand_recheck expand_show expand_promote \
        shadow shadow_load shadow_recheck shadow_show \
        mine mine_again mine_traces mine_traces_recheck mine_traces_show mine_traces_promote \
        trace_seed trace_matrix trace_check

help:  ## list the commands
	@awk 'BEGIN {FS = ":.*## "} /^[a-z_]+:.*## / {printf "  %-21s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# lint: every rule in tools/lint/RULES.md over the RTL, checkers and
#       testbenches; fails on any error. RULES=C1,S2 for a subset, FILES=sva
#       for part of the tree.
lint:  ## lint RTL, checkers and testbenches; fails on any error (RULES=, FILES=)
	@$(PYTHON) $(SV_LINT) $(if $(RULES),--rules $(RULES)) $(FILES)

lint_report:  ## the same report, always exit 0
	@$(PYTHON) $(SV_LINT) --report-only $(if $(RULES),--rules $(RULES)) $(FILES)

# lint_self_check: the linter's own fixture cases for P4 and P5 (SELF_CHECK_P4
#                  in sv_lint.py) - each a small checker with the findings it
#                  must give; fails if any case gives others
#                  - and for R1 (SELF_CHECK_R1), each a small RTL module
.PHONY: lint_self_check
lint_self_check:  ## self-check of the P4 / P5 and R1 lint rules on fixed cases
	@$(PYTHON) $(SV_LINT) --self-check

# lint_evidence: the full report saved as evidence/lint/<date>_lint.txt; the
#                report's first line names the commit it was run on
lint_evidence:  ## save the full report to evidence/lint/<date>_lint.txt
	@mkdir -p $(EVIDENCE)/lint
	@out=$(EVIDENCE)/lint/$$(date +%F)_lint.txt; \
	$(PYTHON) $(SV_LINT) --report-only > $$out && echo "lint report saved to $$out"

# contract: each module's header, parameters and ports - never its body - as
#           build/contract/<unit>.json and .md, with index.md and the gaps
contract:  ## extract every module's contract to build/contract/
	@$(PYTHON) $(CONTRACT)

# mutants: the mutation sites, listed without running anything - the
#          mechanical mutants and the AI-written ones (OPERATORS=AIM for those)
mutants:  ## list the mutants (MODULE=, OPERATORS=, SAMPLE=, SEED=)
	@$(PYTHON) $(MUTATION) --list $(MUTATION_ARGS)

# mutants_check: every mutant screened with make lint, none simulated - how
#                many are legal code, how many lint already catches. A few
#                minutes for all of them; stillborn should read 0.
mutants_check:  ## health check of the mutant generator: lint-screen every mutant, no simulation
	@$(PYTHON) $(MUTATION) --check $(MUTATION_ARGS)

# ai_mutants: the AI step that writes mutants. Claude Code, run on this machine
#             read-only, reads one module at a time and proposes faults that
#             need the design's meaning - the ones no mechanical operator can
#             make. Each proposal passes a deterministic gate (the lines exist,
#             the edit is small and real, not a mutant already made, legal
#             code that lint accepts) before it is stored in ai/mutants/, from
#             where make mutate runs it beside the mechanical ones as operator
#             AIM. Run it again to add more. Simulates nothing.
ai_mutants:  ## AI-written, design-aware mutants, gated and stored in ai/mutants/ (MODULE=, COUNT=, MODEL=, EFFORT=, DRY=1)
	@$(PYTHON) ai/scripts/write_mutants.py $(WRITE_ARGS)

# ai_check: is the agent ready? One small request with the same command, tools
#           and permission settings as the real tasks: checks the login, that
#           the answer comes back as structured data, that the RTL can be read
#           and that the testbenches cannot. Costs a few thousand tokens.
ai_check:  ## check that Claude Code is installed, logged in and held to read-only by the settings (MODEL=, EFFORT=)
	@$(PYTHON) ai/scripts/check_agent.py $(AGENT_ARGS)

# triage: the AI step, before any simulation. Claude Code, run on this
#         machine read-only, judges each mutant that passes lint: can the edit
#         change the module's behaviour (plausible) or not (equivalent)? Writes
#         build/mutation/triage.json; nothing is taken on trust - see AUDIT.
#         Uses your Claude Code login; DRY=1 shows what would be sent.
triage:  ## AI triage of the mutants before the tests, read-only (MODULE=, CHUNK=, MODEL=, RESUME=, DRY=1)
	@$(PYTHON) ai/scripts/triage_mutants.py $(TRIAGE_ARGS)

# judge: the AI step after the tests (the recommended order). The survivors
#        in the module records that the designer has not decided are judged:
#        a real gap, or an edit that changes nothing. Each judgement is added
#        to its mutant in the record, beside any earlier one.
judge:  ## AI judgement of the surviving mutants in the records, read-only (MODULE=, MODEL=, EFFORT=, RESUME=, DRY=1)
	@$(PYTHON) ai/scripts/triage_mutants.py --judge $(TRIAGE_ARGS)

# decide: the designer's decision on survivors, added to the record with its
#         reason: equivalent (changes nothing that can be observed), accepted
#         (a real difference left open on purpose), or gap (real, still to be
#         closed by a property or test).
decide:  ## record your decision on survivors: IDS=<id>,<id> AS=equivalent|accepted|gap WHY="the reason"
	@$(PYTHON) tools/mutation/record.py decide --ids "$(IDS)" $(if $(AS),--as $(AS)) --why "$(WHY)"

# drop: withdraw AI-written mutants after reading them - a fault no designer
#       would make, or one a mechanical operator already makes. Each is taken
#       out of ai/mutants/ and marked withdrawn in the record with the reason;
#       the agent is shown what was withdrawn and does not write it again.
drop:  ## withdraw AI-written mutants: IDS=<id>,<id> WHY="the reason"
	@$(PYTHON) tools/mutation/record.py drop --ids "$(IDS)" --why "$(WHY)"

# Gap closure - the AI step that writes the missing checkers for the survivors
#   decided as gap (make decide AS=gap). One module at a time (MODULE= is
#   required). The agent works in a scratch folder outside the repository and
#   changes nothing in it; the rules are ai/tasks/close_gaps/RULES.md. In order:
#     make close_gaps    the agent writes new checkers in scratch; a gate checks
#                        them (lint, the testbench passes on the real RTL)
#     make close_load    FROM=<evidence/ai_runs folder>: a kept run, e.g. from
#                        another machine, back into scratch - no AI
#     make close_recheck the gate again, no AI, after you edit the scratch files
#     make close_show    read what it wrote, any edit as a diff, any request
#     make close_mutate  run the gap mutants against the scratch checkers (no AI)
#     make close_promote copy the result into sva/ - the designer's call
#     make mutate MODULE=<m> IDS=<ids>   verify on the real tree, as always
#   Every step is logged to evidence/ai_runs/ and the module's record.
close_gaps:  ## AI writes checkers for a module's gap survivors, in scratch (MODULE=, IDS=, MODEL=, EFFORT=, DRY=1; CLOSE_TARGET=tb_top_cocotb in the environment for pmic_top's cocotb suite)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/close_gaps.py run --modules $(MODULE) $(if $(IDS),--ids $(IDS)) $(AGENT_ARGS) \
	  $(if $(DRY),--dry-run) $(NO_RECORD)

close_show:  ## read the scratch run: summary, new checker files, diff of any edit (MODULE=, RUN=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/close_gaps.py show $(CLOSE_ARGS)

close_load:  ## rebuild a scratch run from a kept run in evidence/ai_runs/ and gate it, no AI (MODULE=, FROM=<folder>)
	@test -n "$(MODULE)" -a -n "$(FROM)" || { echo "MODULE=<module> FROM=<evidence/ai_runs folder> are required"; exit 1; }
	@$(PYTHON) ai/scripts/close_gaps.py load --modules $(MODULE) --from $(FROM) $(NO_RECORD)

close_recheck:  ## run the gate again on a scratch run, no AI - after a hand edit of its out/ files (MODULE=, RUN=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/close_gaps.py recheck $(CLOSE_ARGS)

close_mutate:  ## run the gap mutants against the scratch checkers, no AI (MODULE=, RUN=, JOBS=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/close_gaps.py mutate $(CLOSE_ARGS) $(if $(JOBS),--jobs $(JOBS))

close_promote:  ## copy the scratch checkers into sva/ after you have read them (MODULE=, RUN=, APPROVE_EDITS=1)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/close_gaps.py promote $(CLOSE_ARGS) $(if $(APPROVE_EDITS),--approve-edits)

# Checker expansion - the AI step that compares a module's checker against its
#   extracted contract (make contract, at HEAD) and adds the checks that are
#   missing. One module at a time (MODULE= is required). The agent works in a
#   scratch folder (build/checker_expansion/) and changes nothing in the
#   repository; the rules are ai/tasks/expand_checkers/RULES.md. In order:
#     make contract        the contracts, at HEAD - the step refuses an older one
#     make expand          the agent adds checks in scratch; a gate checks them
#                          (lint, verdict PASS on the real RTL, every new cover
#                          hit, no cover lost, the answer matches the file)
#     make expand_load     FROM=<evidence/ai_runs folder>: a kept run back into
#                          scratch - no AI
#     make expand_recheck  the gate again, no AI, after you edit the scratch files
#     make expand_show     read the clause table and the new checker
#     make expand_promote  copy the result into sva/ - the designer's call
#   Every run is logged to evidence/ai_runs/. The options are those of the
#   gap-closure steps (CLOSE_ARGS).
expand:  ## AI adds the checks a module's contract is missing to its checker, in scratch (MODULE=, MODEL=, EFFORT=, DRY=1)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/expand_checkers.py run --modules $(MODULE) $(AGENT_ARGS) $(if $(DRY),--dry-run) $(NO_RECORD)

expand_show:  ## read the scratch run: clause table, new covers' hits, the new checker (MODULE=, RUN=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/expand_checkers.py show $(CLOSE_ARGS)

expand_load:  ## rebuild a scratch run from a kept run in evidence/ai_runs/ and gate it, no AI (MODULE=, FROM=<folder>)
	@test -n "$(MODULE)" -a -n "$(FROM)" || { echo "MODULE=<module> FROM=<evidence/ai_runs folder> are required"; exit 1; }
	@$(PYTHON) ai/scripts/expand_checkers.py load --modules $(MODULE) --from $(FROM) $(NO_RECORD)

expand_recheck:  ## run the gate again on a scratch run, no AI - after a hand edit of its out/ files (MODULE=, RUN=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/expand_checkers.py recheck $(CLOSE_ARGS)

expand_promote:  ## copy the expanded checker into sva/ after you have read it (MODULE=, RUN=, APPROVE_EDITS=1)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/expand_checkers.py promote $(CLOSE_ARGS) $(if $(APPROVE_EDITS),--approve-edits)

# Shadow model - the AI step that writes an independent model of a module
#   from its extracted contract alone (make contract, at HEAD) and runs it
#   beside the real RTL in the differential harness (tools/shadow). One
#   module at a time (MODULE= is required). The agent works in a scratch
#   folder (build/shadow_model/), never sees the RTL, the checker or the
#   testbench, and changes nothing in the repository; the rules are
#   ai/tasks/shadow_model/RULES.md. In order:
#     make contract        the contracts, at HEAD - the step refuses an older one
#     make shadow          the agent writes the model; a gate checks it; the
#                          harness compares it with the RTL; the agent fixes
#                          or explains every divergence (SEEDS=, CYCLES=)
#     make shadow_load     FROM=<evidence/ai_runs folder>: a kept run back into
#                          scratch, checked at once - no AI
#     make shadow_recheck  the gate and the harness again, no AI, after you
#                          edit the scratch model
#     make shadow_show     read the summary, the model and the divergences
#   Every run is logged to evidence/ai_runs/ (RECORD=0 leaves it out).
shadow:  ## AI writes a module's shadow model from its contract; the harness compares it with the RTL, in scratch (MODULE=, SEEDS=, CYCLES=, MODEL=, EFFORT=, DRY=1)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/shadow_model.py run --modules $(MODULE) $(SHADOW_SIZE) $(AGENT_ARGS) $(if $(DRY),--dry-run) $(NO_RECORD)

shadow_show:  ## read the scratch run: clause table, divergence classes and verdicts, the model (MODULE=, RUN=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/shadow_model.py show $(CLOSE_ARGS)

shadow_load:  ## rebuild a scratch run from a kept run in evidence/ai_runs/ and check it, no AI (MODULE=, FROM=<folder>, SEEDS=, CYCLES=)
	@test -n "$(MODULE)" -a -n "$(FROM)" || { echo "MODULE=<module> FROM=<evidence/ai_runs folder> are required"; exit 1; }
	@$(PYTHON) ai/scripts/shadow_model.py load --modules $(MODULE) --from $(FROM) $(SHADOW_SIZE) $(NO_RECORD)

shadow_recheck:  ## run the gate and the harness again on a scratch run, no AI - after a hand edit of its model (MODULE=, RUN=, SEEDS=, CYCLES=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/shadow_model.py recheck $(CLOSE_ARGS) $(SHADOW_SIZE)

# Trace mining - no AI. The module's passing runs (its own testbench, and the
#   shadow harness's stimulus where it has a profile) are captured with a
#   VCD, and a fixed set of templates is tested over every sampled clock: a
#   candidate is kept only if no counted clock broke it and it has enough
#   support. Candidates, not facts - the mine_traces AI step, or the
#   designer, judges them. The capture runs in rounds, with fresh seeds and
#   longer runs, until the traces stop reaching anything new, and writes a
#   trace-quality report (quality.md) of what they cannot speak about.
#   Output in build/trace_mining/<module>/.
#     make mine        capture the traces, then mine them
#     make mine_again  mine the captured traces again (other MINE_OPTS)
mine:  ## capture a module's passing runs as VCD until they saturate, then mine candidate invariants, no AI (MODULE=, SHADOW=0, SEEDS=, CYCLES=, CAPTURE_OPTS=, MINE_OPTS=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) tools/trace_mining/capture.py --module $(MODULE) $(if $(filter 0,$(SHADOW)),--no-shadow) $(SHADOW_SIZE) \
	    $(CAPTURE_OPTS)
	@$(PYTHON) tools/trace_mining/mine.py --module $(MODULE) $(MINE_OPTS)

mine_again:  ## mine the traces already captured again, no AI - other thresholds (MODULE=, MINE_OPTS=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) tools/trace_mining/mine.py --module $(MODULE) $(MINE_OPTS)

# Trace-mined checkers - the AI step that judges a module's mined candidates
#   (make mine) against its contract, checker, testbench and RTL: each one is
#   intended, already_checked, coincidence or looks_wrong, and an intended one
#   gets a property. The agent reads only and changes nothing; the script
#   renders the properties into a scratch copy of the checker
#   (build/mine_traces/), in a section of their own, and keeps those that
#   pass lint, the module's testbench on the real RTL and the cover checks.
#   Coincidences are reported as test weaknesses and looks_wrong as bug
#   candidates; neither is acted on. The rules are
#   ai/tasks/mine_traces/RULES.md. In order:
#     make contract              the contracts, at HEAD - the step refuses an older one
#     make mine                  the candidates
#     make mine_traces           the agent judges them; the gate checks each
#                                property (MUTANTS=1: and runs the surviving
#                                mutants against the result)
#     make mine_traces_recheck   the gate again on the kept answer, no AI
#     make mine_traces_show      read the verdicts and the new section
#     make mine_traces_promote   copy the result into sva/ - the designer's call
#   Every run is logged to evidence/ai_runs/ (RECORD=0 leaves it out).
mine_traces:  ## AI judges a module's mined candidates and writes the intended ones as properties, gated in scratch (MODULE=, MODEL=, EFFORT=, MUTANTS=1, DRY=1)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/mine_traces.py run --modules $(MODULE) $(AGENT_ARGS) $(if $(filter-out 0,$(MUTANTS)),--mutants) \
	    $(if $(DRY),--dry-run) $(NO_RECORD)

mine_traces_recheck:  ## run the gate again on a scratch run's kept answer, no AI (MODULE=, RUN=, MUTANTS=1)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/mine_traces.py recheck --modules $(MODULE) $(if $(RUN),--run $(RUN)) $(if $(filter-out 0,$(MUTANTS)),--mutants)

mine_traces_show:  ## read the scratch run: the verdicts, the kept and refused properties, the new section (MODULE=, RUN=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/mine_traces.py show --modules $(MODULE) $(if $(RUN),--run $(RUN))

mine_traces_promote:  ## copy the checker with the kept properties into sva/ after you have read it (MODULE=, RUN=)
	@test -n "$(MODULE)" || { echo "MODULE=<module> is required"; exit 1; }
	@$(PYTHON) ai/scripts/mine_traces.py promote --modules $(MODULE) $(if $(RUN),--run $(RUN))

# status: each module's record in a few lines - the score, and the survivors
#         still to be decided or closed
status:  ## the present state of each module's mutation record (MODULE=)
	@$(PYTHON) tools/mutation/record.py show $(if $(MODULE),--modules $(MODULE))

# setup_check: is everything these commands need installed? Reads only.
setup_check:  ## check that the tools these commands need are installed
	@$(PYTHON) tools/setup_check.py

# mutate: mutation testing - each mutant in a scratch copy of the RTL against
#         its module's own testbench. All 17 modules take hours: run it on
#         your machine, a module at a time if you like. The report lands in
#         build/mutation/<run>/, and each mutant's outcome is added to its
#         module's record in evidence/mutation/.
mutate:  ## run mutation testing (MODULE=, OPERATORS=, SAMPLE=, SEED=, JOBS=, IDS=, TARGET=tb_top_cocotb, SIM_ARGS=, RESUME=, TWO_PASS=1, SLICE=, FIRST_FAIL=1, BASELINE_TIMEOUT=s) - hours for all
	@$(PYTHON) $(MUTATION) $(MUTATION_ARGS)

check_scripts:  ## syntax-check every script in this folder
	@rc=0; \
	for f in $$(find tools ai -name '*.py' 2>/dev/null); do \
	  $(PYTHON) -c 'import ast, sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' "$$f" || rc=1; \
	done; \
	for f in $$(find tools ai -name '*.sh' 2>/dev/null); do bash -n "$$f" || rc=1; done; \
	if [ $$rc = 0 ]; then echo "scripts check clean"; else echo "script check failed"; exit 1; fi

# Traceability - no AI, no simulation. The requirement tables in
#   requirements/<module>.json and requirements/system.json name each
#   requirement (a stable id, its verbatim quote, its source and hash) and the
#   evidence linked to it; the matrix is built from them and from the
#   records already in evidence/ and the newest regression results
#   (tools/traceability/).
#     make trace_seed    seed the tables from the clause tables of the
#                        shadow-model and expand_checkers runs, the kept
#                        trace-mined properties and the README - a first draft
#                        for the designer's review; a table that exists is
#                        left alone (MODULE= for some, SYS for system.json)
.PHONY: trace_seed

trace_seed:  ## seed requirements/<module>.json from the clause tables - a first draft for review; existing tables are left alone (MODULE=)
	@$(PYTHON) tools/traceability/seed.py $(if $(MODULE),--modules $(MODULE))

# trace_matrix: the requirements traceability matrix - the requirement tables
#   against the recorded evidence (contracts at HEAD, checkers, mutation
#   records, the newest regression's cover hits, test inventories, coverage
#   bins, shadow-model, gap-closure and trace-mining runs). Writes
#   build/trace_matrix/ (index.md, <module>.md, gaps.md, suggestions.md,
#   matrix.csv, matrix.json); runs no simulation. Stale inputs are flagged,
#   not refused. The headline numbers count confirmed links only.
.PHONY: trace_matrix

# TRACE_RECORD: --record when RECORD=1 is given on the command line or in
#               the environment - RECORD's default of 1 is for the mutation
#               steps, and a plain make trace_matrix records nothing.
#               RECORD=1 keeps the build in evidence/traceability/<date>_matrix/
#               with a ledger row, once make trace_check passes on it and
#               the tracked inputs have no uncommitted change.
TRACE_RECORD = $(if $(and $(filter 1,$(RECORD)),$(filter command line environment,$(origin RECORD))),--record)

trace_matrix:  ## build the traceability matrix and gap report in build/trace_matrix/ from requirements/ and the recorded evidence, no simulation (RECORD=1 keeps it in evidence/traceability/)
	@$(PYTHON) tools/traceability/trace_matrix.py $(TRACE_RECORD)

# trace_check: the matrix's self-check (tools/traceability/trace_check.py) -
#   the tables' form; ids unique and never reused against every committed
#   version of a table; every link target present; every input read and
#   hashed; the kills reconciled with the mutation records; the labels equal
#   to a fresh parse of sva/; two builds byte-identical; and the fixtures, a
#   fake module in tools/traceability/fixtures/ whose gaps are known in
#   advance. Fails on any error. Stale inputs and stale quotes are warnings
#   (the matrix builds with them flagged); STRICT=1 fails on them too, and
#   FAST=1 skips the two-build comparison.
.PHONY: trace_check

trace_check:  ## self-check of the traceability matrix: tables, ids, links, inputs, kill totals, labels, determinism, fixtures; fails on any error (STRICT=1, FAST=1)
	@$(PYTHON) tools/traceability/trace_check.py $(if $(filter 1,$(STRICT)),--strict) $(if $(filter 1,$(FAST)),--no-determinism)
