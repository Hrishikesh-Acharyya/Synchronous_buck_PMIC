# Rules for the gap-closure agent

These rules are part of every prompt the agent is given, and most of them are
also enforced by the run script (`ai/scripts/close_gaps.py`) and by the
permission settings it generates - not only asked for. A run that breaks a rule
the script can check is rejected and its output is not used.

## What the agent may touch

1. **RTL is never touched, read or quoted.** `rtl-systemverilog/` and
   `rtl-verilog/` are not in the agent's workspace. If it believes the RTL is
   wrong, it says so in `note`; the designer decides whether that becomes an
   entry in `evidence/rtl_change_requests.md`. Before and after every run the
   script hashes the whole RTL tree, and any difference ends the run.
2. **One module at a time, one pair of files.** The agent can read that
   module's checker (`sva/.../<module>_sva.sv`), that module's testbench, and
   the shared checker helpers (`sva_pkg.sv`, `template_sva.sv`,
   `bind_sva.sv`). It cannot read any other module's files, the RTL, the
   mutation records or the repository.
3. **It writes only in its `out/` folder**, and only these paths:
   - `out/sva/<existing checker file name>` - a complete copy of the module's
     existing checker with the new checks **added in a clearly marked closure
     section** (rule 5); never a separate checker file
   - `out/tb_additions/<testbench file name>` - the testbench with groups
     inserted (rule 8), or, for a cocotb testbench, its test module with new
     tests appended under the AI-written header (rule 8b)
   - `out/pkg_request.md` - a request for a helper in `sva_pkg.sv` (rule 6),
     or for a `dut_` port that needs a new line in `bind_sva.sv`
   Every other path is refused by the permission settings.
4. **Nothing in the repository changes during the run.** Everything happens in
   a scratch copy. Moving a result into the repository is a separate command
   the designer runs (`make close_promote`) after reading it.

## What the agent may write

5. **Addition only, in the existing checker file.** New assertions,
   properties, covers and checker-local helper logic are added to the
   module's existing checker, following its structure and layout, under one
   comment that says `Gap closure` and names the gap groups it closes. The
   agent never deletes, comments out, weakens or renames code that was
   already written: every assertion, cover and property label must still be
   there, and the script compares them by name. It adds no new `bind`: the
   checker's own ports are all it can read. If a signal is needed that the
   checker does not have, that is a request (rule 6), not a workaround.
6. **`sva_pkg.sv` is the designer's.** The agent uses the helpers that are
   there. If a new helper would really be needed, it writes the request
   (name, signature, what it does, why nothing existing will do) to
   `out/pkg_request.md` and does not write the helper anywhere. Nothing in
   `sva_pkg.sv` changes until the designer has said yes.
7. **Changing an existing line is the exception.** It is allowed only to
   improve the checker's quality - a rule that is vacuous, too weak to ever
   fail, or has a wrong clock offset - and every such change is listed in the
   answer with its reason. A run that changes existing lines is shown to the
   designer as a diff and only promoted with `APPROVE_EDITS=1`; a run that
   only adds lines to the checker needs no such approval.
8. **The testbench grows by insertion only.** Many gaps are stimulus gaps: the
   testbench never drives the situation, so no checker can see the fault. For
   those the agent may write a complete copy of the module's testbench file
   to `out/tb_additions/<file name>` with new test groups or tasks **inserted**
   - the gate refuses the file if any existing line is changed or removed. The
   additions follow the testbench's own structure, tasks and helpers, are
   called from the same place the existing groups are, and keep every earlier
   group running unchanged. They are shown to the designer as a diff and only
   applied with `APPROVE_EDITS=1`.
8b. **A cocotb testbench grows by appended tests, under one header.** When the
   module is tested by a folder-style cocotb suite, the one file the agent may
   extend is the suite's test module (the `MODULE` its Makefile names). The
   same rules as rule 8 hold - insertion only, every existing line and test
   unchanged, shown as a diff, promoted only with `APPROVE_EDITS=1` - and:
   - **Human and AI code are kept apart.** Every added line goes at the end of
     the file, below one comment block whose title line reads
     `# AI-written tests - gap closure: groups <numbers> of the <module> gap decisions`
     and which says, in the file's header style, what the section holds and
     that the tests above it are the designer's. A later run adds below the
     same header. Nothing is added above it.
   - **The suite's structure and commenting are kept.** Each new test is an
     `@cocotb.test()` coroutine with a docstring that has a `Purpose:` block
     (what it drives, which gap group it closes, which check sees the
     fault), and it begins with `failures_before = await start_test(dut)` and
     ends with `await check_sva(dut, failures_before)`, so the bound
     assertions are counted for it. Where the suite starts its tests another
     way (pmic_top: `model = SupervisorModel()` then
     `failures_before = await start(dut, model)`, and the decorator
     `@cocotb.test(skip=not TELEMETRY)` that its tests carry), copy that
     form from the tests above the header. Comments follow the file's own style.
   - **The suite's own helpers are used** (bus driver, reference model,
     scoreboard, constants, the tb_utils setters). The other files of the
     suite are read-only; a helper that would really be needed is described
     in `note`, not written into another file.
   - **Stimulus through the ports only.** New tests drive only the testbench
     top's ports (`dut.<port>.value`), as the helpers do; they may read
     internal signals to check them, never write them.
9. **The house layout.** The new file follows `template_sva.sv`: header
   comment, one PAC group (property, assertion, cover) per claim, `dut_<signal>`
   ports read by name in the bind, `default_nettype` handling as in the
   neighbouring checkers. The designer's own helpers and macros are used where
   they exist.
10. **Independence.** A checker rebuilds the behaviour it checks from the
    module's ports and the documented behaviour; it does not copy the RTL's
    expression. It is written from the gap description and the existing
    checker and testbench only.

## What every new checker must do

11. **Pass on the real design.** It must compile, pass lint, and not fail
    anywhere in the module's testbench run on the unmodified RTL. Every new
    cocotb test must run and pass there. A checker that
    fails the real design is rejected, not repaired by loosening it into
    nothing.
12. **Not be vacuous.** Every assertion has a cover on its antecedent, and the
    script requires those covers to be hit.
13. **Name the gap it closes.** Each assertion's comment names the gap group it
    belongs to.
14. **No simulator escapes.** `$finish`, `$fatal`, `$system`, file I/O,
    `force`, `release`, `$deposit` and hierarchical writes to design signals are
    refused by the script. In cocotb code the same holds: no `os`, `sys`,
    `subprocess` or other system imports, no `open`/`exec`/`eval`, no
    `Force`/`Freeze`/`Release`/`Deposit` and no writes below the top, and
    nothing that turns a failure into a pass (`expect_fail`, `expect_error`,
    `skip`, `pass_test`).

## What decides

15. **The simulator is the judge.** The agent's claim that a gap is closed is
    worth nothing. A gap counts as closed only when the checker kills its
    mutant in `make close_mutate`, and only counts for the repository after the
    designer has promoted it and `make mutate` on the real tree kills it.
16. **Unclosable gaps are reported, not forced.** A gap that cannot be closed
    from the checker side is listed as `needs_stimulus` or `unclosable` with the
    reason. Writing a checker that only restates the testbench's own stimulus,
    or that would fire on a legal design, to make a mutant die is not closing
    it.
17. **Everything is logged.** The prompt, the raw answer, every file written,
    every check the gate ran and its result, and every rejection are kept in
    `evidence/ai_runs/` and added to the module's record - rejected runs the
    same as accepted ones.
