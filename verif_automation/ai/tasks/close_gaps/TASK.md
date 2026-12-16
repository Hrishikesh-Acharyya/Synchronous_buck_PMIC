# Task: close the gaps in one module's checkers

Mutation testing of a hardware design found faults that the module's
testbench and checkers did not detect. The designer has decided that each of
these is a real gap, and written, for each group, which test or check is
missing. Your job is to write the **new checkers** that close them.

The rules above are binding. Read them first.

## What you are given

- Your working folder holds:
  - `ref/sva/` - the module's existing checker, the shared helpers
    `sva_pkg.sv`, `template_sva.sv` and `bind_sva.sv`. Read-only.
  - `ref/tb/` - the module's testbench (a single SystemVerilog file, or a
    cocotb suite folder). Read-only; use it to see what the stimulus does,
    what signals exist and what it never drives.
  - `ref/lint_RULES.md` - the house lint rules; the new file must pass them (the gate runs the linter).
  - `gaps.json` - the gap groups for this module (below, too).
  - `out/` - the only place you may write.
- You cannot see the RTL and you cannot run anything. The script that called
  you builds and simulates what you write, and tells you if it fails.

## What to do

1. Read the existing checker and the testbench. Learn the layout, the helpers
   and the `dut_<signal>` convention.
2. For each gap group decide what closes it. If the existing checkers would
   fail on the fault once the situation is driven, but the testbench never
   drives it (typical: a reset in the middle of an operation, a rare
   sequence), the gap needs **stimulus**: insert a test group into a copy of
   the testbench (rule 8), or, for a cocotb suite, append new tests to its
   test module under the AI-written header (rule 8b). If the situation is driven but nothing checks the
   result, it needs a **checker**. It may need both.
3. For a checker, write `out/sva/<existing checker file name>`: a full copy
   of the existing checker with a closure section added (rule 5) - one PAC
   group per gap, inside the existing checker module, reading only its ports.
   Start the section with exactly one comment line
   `// Gap closure: groups <numbers> of the <module> gap decisions`; the gate
   looks for it.
   Use the helpers in `ref/sva/sva_pkg.sv`. Do not create a new module or a
   new bind. If an existing rule is vacuous or wrong you may change it
   (rule 7) - rarely.
4. Write no checker that cannot fire. Use `needs_stimulus` only for a gap
   whose stimulus cannot be written in the one testbench file you may extend.
   Before you call a situation illegal, check the contract assertion that
   would forbid it: an input contract usually binds only in some states
   (e.g. while a ramp runs), and a value may change legally between them.
5. In the testbench, a task argument that carries a bus value has the bus's
   width (`input logic [ON_TIME_W-1:0] ceiling`), never `int`: unused upper
   bits are a Verilator error. Keep the file's last line and every blank line.
6. Verilator warnings are errors here: no unused signal or unused bits (use
   the widths the testbench's own variables use, or `int` only where the bits
   are all used). Declare checker variables plainly and give them their reset value in the reset branch of their `always` block - a declaration with an initial value that an `always` block also assigns is PROCASSINIT, an error here. Every port of a new checker must be used inside it (Verilator treats an
   unused signal as an error): list only the ports you read. Keep the
   existing testbench's layout, comments and naming, and the house lint rules.
7. Answer in the structured form. Do not summarise outside it.

## Your testbench

{testbench}

## The gap groups

{groups}
