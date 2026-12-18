# Task: judge the trace-mined candidate invariants of one module

`make mine` ran the module `<module>` in its own testbench and in the
shadow-model harness, recorded every signal at every clock, and listed the
rules that no sampled clock broke: candidate invariants. Each comes from a
fixed template (a range, an implication, a next-clock rule, a counter step,
a past relation, a pulse width, ...). Your job is to judge every candidate -
is it something the module promises, something the checker already checks, a
coincidence of the stimulus, or a sign of a fault - and to write the property
for each one that the module promises and the checker does not yet check.

It also listed anomalies: rules that held on a large support but were broken
on a few clocks, each break with a window of the signals around it. A break
of a rule that nearly always holds is where a legal corner case, a property
nobody checks, or a fault shows. Judge every anomaly too.

The rules above are binding. Read them first.

## What you are given

- Your working folder holds, all read-only:
  - `ref/candidates.json` and `ref/candidates.md` - the candidates. Each has
    an id (`M1`, ...), its template, the rule in the module's names, its
    support (the clocks on which it was tested and held, per trace), and a
    drafted property in the checker's names (`sva`, with its `cover`), or
    `expressible: false` with the signals the checker cannot see. After
    the candidates come the anomalies (`N1`, ...) with their breaks, and
    the events (`E1`, ...) with a window of the signals around each break
    (`*0` is the break's clock, `R` a clock in reset).
  - `ref/quality.md` - the trace-quality report: how long the traces were,
    when the capture stopped adding stimulus, what each signal and state
    register reached, and what the traces cannot speak about.
  - `ref/trace_mining_README.md` - how the traces were taken, what each
    template means and how candidates were pruned.
  - `ref/contract/` - the module's contract as `make contract` extracts it:
    its description, parameters and ports; `pmic_types_pkg.md` holds the
    package's constants.
  - `ref/sva/{checker}` - the module's existing checker, and the shared
    helpers `sva_pkg.sv`, `template_sva.sv`, `bind_sva.sv` (which shows how
    the checker's ports are wired to the module).
  - `ref/tb/` - the module's testbench: what the stimulus does, and what it
    never does.
  - `ref/rtl/{rtl}` - a copy of the module's RTL, to read. It is the
    specification; never propose a change to it.
  - `ref/lint_RULES.md` - the house lint rules the new checker must pass.
- You cannot run anything. The script that called you renders, lints and
  simulates the properties you give, and keeps only those that pass.

## What to do

1. Read the contract, the checker's header and each of its groups, so you
   know what is promised and what is already checked.
2. For every candidate, in order, give one verdict - `intended`,
   `already_checked`, `coincidence` or `looks_wrong` - and the reason
   (rules 4 to 6). For `already_checked`, list the existing assertion labels
   that would fail if the rule were broken. For `coincidence`, say what legal
   behaviour the stimulus never produced. For `looks_wrong`, quote the
   contract or comment it contradicts.
3. For every `intended` candidate the checker can express, give the group's
   `name`, the `property` body, the `cover`, the failure `message` and the
   `purpose` text (rules 7 and 8). Leave all five empty for every other
   candidate, and for an intended one the checker cannot see - unless you
   can restate it over the checker's own ports and `$past` (rule 11): then
   give the five for the restated property.
4. For every anomaly, in order, read the window of each event it names and
   give one verdict - `legal_corner_case`, `unchecked_property` or
   `bug_candidate` - with the reason (rules 12 and 13). For
   `unchecked_property` give the property the break shows (name, property,
   cover, message, purpose); for `legal_corner_case` you may give the
   weaker property that does hold; for `bug_candidate` give none.
5. Use `note` for anything else the designer should know: a pattern across
   candidates, a gap in the testbench the coincidences point to.

## The candidates

{candidates}
