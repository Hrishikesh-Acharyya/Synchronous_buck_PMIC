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
  - `ref/tb/` - the module's testbench. Read-only; use it to see what the
    stimulus does, what signals exist and what it never drives.
  - `ref/lint_RULES.md` - the house lint rules; the new file must pass them (the gate runs the linter).
  - `gaps.json` - the gap groups for this module (below, too).
  - `out/` - the only place you may write.
- You cannot see the RTL and you cannot run anything. The script that called
  you builds and simulates what you write, and tells you if it fails.

## What to do

1. Read the existing checker and the testbench. Learn the layout, the helpers
   and the `dut_<signal>` convention.
2. For each gap group, decide: can a checker close it - does the testbench
   already drive the situation, so that an assertion would see the fault?
3. Write one new file, `out/new_sva/<module>_closure_sva.sv`, holding a new
   checker module and its `bind`. One PAC group per gap. Use the helpers in
   `ref/sva/sva_pkg.sv`. If an existing checker's rule is vacuous or wrong, you
   may write a revised full copy in `out/edits/` (rule 7) - rarely.
4. For a gap the testbench never stimulates, write no checker that cannot
   fire; list it as `needs_stimulus` and say what the stimulus must do.
5. Answer in the structured form. Do not summarise outside it.

## The gap groups

{groups}
