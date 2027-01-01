# Rules for the checker-expansion agent

These rules are part of every prompt the agent is given, and most of them are
also enforced by the run script (`ai/scripts/expand_checkers.py`) and by the
permission settings it generates - not only asked for. A run that breaks a rule
the script can check is rejected and its output is not used.

## What the agent may touch

1. **RTL is never touched, read or quoted.** `rtl-systemverilog/` and
   `rtl-verilog/` are not in the agent's workspace. It works from the module's
   contract (`ref/contract/`), which holds the file header, the parameters and
   the ports - never the module's body. If it believes the RTL or the contract
   is wrong, it says so in `note`; the designer decides. Before and after every
   run the script hashes the whole RTL tree, and any difference ends the run.
2. **One module at a time.** The agent can read that module's contract, its
   checker (`sva/.../<module>_sva.sv`), its testbench, and the shared checker
   helpers (`sva_pkg.sv`, `template_sva.sv`, `bind_sva.sv`). It cannot read
   any other module's files, the RTL, the mutation records or the repository.
3. **It writes only in its `out/` folder**, and only these paths:
   - `out/sva/<existing checker file name>` - a complete copy of the module's
     existing checker with the new checks **added in a clearly marked
     expansion section** (rule 5); never a separate checker file
   - `out/pkg_request.md` - a request for a helper in `sva_pkg.sv` (rule 6),
     or for a `dut_` port that needs a new line in `bind_sva.sv`
   Every other path is refused by the permission settings. The testbench is
   read-only in this task: a clause it never drives is reported as
   `needs_stimulus`, not forced.
4. **Nothing in the repository changes during the run.** Everything happens in
   a scratch copy. Moving a result into the repository is a separate command
   the designer runs (`make expand_promote`) after reading it.

## What the agent may write

5. **Addition only, in the existing checker file, in its own section.** New
   assertions, properties, covers and checker-local helper logic are added
   to the module's existing checker, following its structure and layout, in
   one section kept apart from the designer's handwritten groups and from
   the gap-closure groups: below the last existing group, directly above
   `endmodule`, opened by the Contract-extracted checkers banner - a block
   comment whose `Section: CONTRACT-EXTRACTED CHECKERS` title, with the
   clause ids and the module, sits between two `////////` rule lines (the
   form is in TASK.md). The gate checks that the banner is there once, in
   that form, below every line the checker had, and that every new label is
   below it. ("There once" means added once: if the checker already has a
   Contract-extracted checkers section from an earlier run, leave that
   banner as it is and open your own section with one new banner below
   every line the checker had, the earlier section included.)
   The agent never deletes, comments out, weakens or renames code that was
   already written: every assertion, cover and property label must still be
   there, and the script compares them by name. It adds no new `bind`: the
   checker's own ports are all it can read. If a signal is needed that the
   checker does not have, the clause is `needs_dut_port` and the request goes
   in `out/pkg_request.md` (rule 6), not a workaround.
6. **`sva_pkg.sv` and `bind_sva.sv` are the designer's.** The agent uses the
   helpers that are there. If a new helper or port would really be needed, it
   writes the request (name, signature, what it does, why nothing existing
   will do) to `out/pkg_request.md` and does not write it anywhere else.
7. **Changing an existing line is the exception.** It is allowed only to
   improve the checker's quality - a rule that is vacuous, too weak to ever
   fail, or has a wrong clock offset - and every such change is listed in the
   answer with its reason. A run that changes existing lines is shown to the
   designer as a diff and only promoted with `APPROVE_EDITS=1`.
8. **The house layout.** The new code follows `template_sva.sv` and the
   checker's own groups: one PAC group (property, assertion, cover) per
   clause, opened by a `Purpose: PAC(Property, Assertion, Cover) Group <n>
   (contract clause <id>):` block that continues the file's numbering, leads
   with the claim in capitals, quotes the clause and names its id, and says
   what the covers show; the assertion's failure reported through
   `sva_pkg::note_failure` with a message that starts with its own label; a
   cover on the assertion's antecedent inside the same group; and the group
   closed by a `////////` rule block, since the lint (rule N3) judges each
   group between two rule lines. Name the pair `a_<claim>` / `c_<claim>`;
   the gate pairs them by that name. Helpers are commented `// <name>: ...`
   above their declaration, and every `always` block starts with its
   `Purpose:` block, as in the existing checker.
9. **Contract claims only.** Each new property states a clause of the
   contract - a sentence of the description, or a port or parameter
   description that promises behaviour. It does not restate the RTL (it
   cannot see it) or the testbench's stimulus, and it never weakens an
   existing property to make room.
10. **Independence.** Prefer what the ports show, and checker-owned models
    built from them, to `dut_` internals: a clause proven only through the
    design's own internal signal passes when the design and the checker agree
    on the same mistake.

## What every new checker must do

11. **Pass on the real design.** It must compile, pass lint, and not fail
    anywhere in the module's testbench run on the unmodified RTL. A checker
    that fails the real design is rejected, not repaired by loosening it into
    nothing.
12. **Not be vacuous.** Every new assertion has a cover on its antecedent, and
    the script reads each new cover's hit count from the run: a new cover at
    zero hits rejects the run. A clause whose antecedent the testbench never
    reaches is reported as `needs_stimulus`, not added.
13. **Leave the old coverage as it was.** Every cover that was hit before is
    still hit, and the number of assertions armed rises by exactly the number
    added.
14. **No simulator escapes.** `$finish`, `$fatal`, `$system`, file I/O,
    `force`, `release`, `$deposit` and hierarchical writes to design signals
    are refused by the script.

## What decides

15. **The simulator is the judge.** The agent's claim that a clause is checked
    is worth nothing. A clause counts as added only when its assertion passed
    on the real RTL and its cover was hit, and only counts for the repository
    after the designer has promoted it.
16. **The answer must match the file.** Every clause of the contract is listed
    once, with its status. Every label the answer names as added is new in
    the file, every new label is named by some clause, and every label named
    as already checking a clause exists in the checker.
17. **Everything is logged.** The prompt, the raw answer, every file written,
    every check the gate ran and its result, and every rejection are kept in
    `evidence/ai_runs/` - rejected runs the same as accepted ones.
