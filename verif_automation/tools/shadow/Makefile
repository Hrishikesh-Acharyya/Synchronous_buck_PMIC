#
# Filename:         Makefile
#
# File Description: cocotb build-and-run for the differential harness: one
#                   RTL module as the top level, driven and compared by
#                   shadow_harness.py. Not run by hand: run_shadow.py calls it
#                   through sim/scripts/run_cocotb.sh, as sim/Makefile runs the
#                   cocotb suites, from a build directory under
#                   verif_automation/build/, so sim_build and results.xml
#                   never land here. No checker and no testbench is compiled:
#                   the RTL alone, which TOPLEVEL elaborates.
#
# Global variables: TB_DIR, RTL_SRCS, SHADOW_UNIT - sources and the top level
#                   SIM, TOPLEVEL_LANG, VERILOG_SOURCES, TOPLEVEL, MODULE,
#                   EXTRA_ARGS - cocotb's variables

# TB_DIR: this folder, from the Makefile's own path, so it runs from any build directory
TB_DIR := $(patsubst %/,%,$(dir $(abspath $(lastword $(MAKEFILE_LIST)))))

# RTL_SRCS: set by run_cocotb.sh - the package first, then every RTL file
RTL_SRCS ?=
# SHADOW_UNIT: the module under test, set by run_shadow.py through SUITE_VARS
SHADOW_UNIT ?=

SIM             ?= verilator
TOPLEVEL_LANG    = verilog
VERILOG_SOURCES  = $(RTL_SRCS)
TOPLEVEL         = $(SHADOW_UNIT)
MODULE           = shadow_harness

# EXTRA_ARGS: from run_cocotb.sh - the Verilator flags, with any -G parameter
#             overrides from the unit's stimulus profile

# PYTHONPATH: the harness imports its sibling modules (stimulus, model_check)
export PYTHONPATH := $(TB_DIR):$(PYTHONPATH)

include $(shell cocotb-config --makefiles)/Makefile.sim
