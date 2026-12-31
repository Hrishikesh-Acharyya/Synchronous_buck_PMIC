#
# Filename:         lint.mk
#
# File Description: Verilator lint of the RTL in both TELEMETRY_EN builds, and a
#                   static check of the repository's own shell and Python
#                   scripts. The house-style linter has its own Makefile in
#                   verif_automation/.
#                   lint also runs one house-style rule, R1 (no output pin
#                   driven to z), over $(SV_DIR): a design rule that a
#                   2-state Verilator run cannot see, kept in this target so
#                   that CI and the mutation screen (which runs this target
#                   on every mutant's tree) both apply it.
#
# Global variables: none
#                   since: SV_LINT_PY, the house-style linter's script

##@ Lint

.PHONY: lint lint_notel lint_all check_scripts

# SV_LINT_PY: the house-style linter (verif_automation/tools/lint/RULES.md).
#             lint runs its rule R1 on $(SV_DIR) - given as an absolute path,
#             so a copy of the tree outside the repository (a mutant's) is
#             linted as RTL - printing each finding as %Warning-R1, the form
#             the mutation screen reads.
SV_LINT_PY := ../verif_automation/tools/lint/sv_lint.py
SV_LINT_R1  = $(PYTHON) $(SV_LINT_PY) --rules R1 --verilator-format $(abspath $(SV_DIR))

# if/else rather than `command -v ... && ... || echo`: in that form a lint
# failure falls through to the fallback and make exits 0.
lint:  ## strict Verilator lint over the RTL, and design rule R1: no output pin driven to z (what CI runs)
	@if command -v $(VERILATOR) >/dev/null 2>&1; then \
	  for top in $(LINT_TOPS); do \
	    $(call say,linting $$top); \
	    $(VERILATOR) --lint-only -Wall $(LINT_WAIVERS) $(RTL) \
	      --top-module $$top || exit 1; \
	  done; \
	  $(call say,design rule R1 - no output pin driven to z); \
	  $(SV_LINT_R1) || exit 1; \
	  $(call ok,lint passed); \
	else \
	  $(call warn,verilator not installed - skipping lint); \
	  $(call say,design rule R1 - no output pin driven to z); \
	  $(SV_LINT_R1) || exit 1; \
	fi

# lint_notel: the TELEMETRY_EN=0 (SPI-less) configuration. UNUSEDSIGNAL is
#             waived for it alone: with the host interface compiled out, the
#             SCK and CS_n pins and the nets that fed the telemetry blocks are
#             legitimately unread. Any other warning still fails.
lint_notel:  ## lint the SPI-less build (TELEMETRY_EN=0; UNUSEDSIGNAL waived)
	@$(call say,linting pmic_top with TELEMETRY_EN=0)
	@$(VERILATOR) --lint-only -Wall $(LINT_WAIVERS) -Wno-UNUSEDSIGNAL $(RTL) \
	    --top-module pmic_top -GTELEMETRY_EN=0
	@$(call ok,lint passed (TELEMETRY_EN=0))

lint_all: lint lint_notel  ## both builds

# check_scripts: bash -n and shellcheck on every shell script, a compile of
#                every Python script. shellcheck is optional locally (it is
#                preinstalled on the GitHub runners); without it the syntax
#                check still runs.
check_scripts:  ## syntax-check the repo's shell and Python scripts (+ shellcheck if installed)
	@rc=0; \
	for f in $(SCRIPTS)/*.sh; do bash -n "$$f" || rc=1; done; \
	if command -v $(SHELLCHECK) >/dev/null 2>&1; then \
	  $(SHELLCHECK) -S warning $(SCRIPTS)/*.sh || rc=1; \
	else \
	  $(call warn,shellcheck not installed - bash -n only); \
	fi; \
	for f in $(SCRIPTS)/*.py ../.github/scripts/*.py; do \
	  $(PYTHON) -c 'import ast, sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' "$$f" || rc=1; \
	done; \
	if [ $$rc = 0 ]; then $(call ok,scripts check clean); else $(call err,script check failed); exit 1; fi
