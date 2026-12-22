# Rules for the trace-mining judge

These rules are part of every prompt the agent is given, and most of them are
also enforced by the run script (`ai/scripts/mine_traces.py`) and by the
permission settings it generates - not only asked for. A run that breaks a rule
the script can check is rejected, and a property that fails a check is not
used.

## What the agent may touch

1. **It reads, it does not write.** The agent has the read tools only. Its
   whole answer is the structured output: one verdict per candidate and, for
   each candidate it judges intended, the text of one property. The script
   writes the checker from that answer, in a scratch copy; nothing in the
   repository changes during the run. Moving a result into `sva/` is a
   separate command the designer runs (`make mine_traces_promote`) after
   reading it.
2. **One module at a time.** The agent can read that module's trace-mining
   candidates, its extracted contract, its checker and the shared checker
   helpers, its testbench, and a read-only copy of its RTL file. It cannot
   read any other module's files, the repository, the mutation records or the
   evidence.
3. **The RTL is the specification.** It is read to understand the module,
   never to be corrected. A candidate that only holds because of what looks
   like a fault in the RTL is `looks_wrong`, with the reason; the designer
   decides. Before and after every run the script hashes the RTL, checker and
   testbench trees, and any difference ends the run.

## How to judge

4. **A candidate is a rule no sampled clock broke, not a fact.** The traces
   come from the module's own testbench and from random shadow-harness
   stimulus. A rule can hold only because the stimulus never tried the case
   that breaks it. Judge each one against what the module promises - its
   contract, its comments, its RTL - not against the traces.
5. **The four verdicts:**
   - `intended` - the module promises it, and no existing assertion would fail
     if it were broken. Write the property (rule 7).
   - `already_checked` - an existing assertion, or a few together, would fail
     if the rule were broken. Name them in `existing`; the labels must be the
     checker's own assertion labels (`a_...`).
   - `coincidence` - the module does not promise it; it held because the
     stimulus never did something legal. Say what that is: it is reported to
     the designer as a weakness of the tests.
   - `looks_wrong` - the rule holds on the traces, but the contract or the
     comments say the module should do otherwise, so the traces may show a
     fault. Quote what it contradicts. It is reported as a bug candidate for
     human review; nothing is changed.
6. **Be strict about `intended`.** A rule that holds only for the parameter
   values the traces used, only for the widths they used, or only because a
   counter never reached a value it legally can, is a `coincidence`, not
   intended. A rule that is the module's promise but needs a signal the
   checker cannot see (the candidate says "not expressible") is `intended`
   with an empty property: it is reported as needing a `dut_` port, never
   added - unless it can be restated over what the checker does see
   (rule 11).

## What the agent may write

7. **A property, not a file.** For an intended, expressible candidate the
   answer gives `name`, `property`, `cover`, `message` and `purpose`. The
   script renders the PAC group around them in the house form - the Purpose
   block, a one-line `// mined:` note with the template and support, the
   property with `@(posedge clk) disable iff (!rst_n)`, the assertion with
   `sva_pkg::note_failure`, the cover, and the closing rule block - in a
   section of its own, below every existing line, opened by a
   `Section: TRACE-MINED CHECKERS` banner. Existing lines are never edited,
   moved or removed.
8. **The property is one expression in the checker's names.** It may use the
   checker's ports, parameters and checker-local signals, literals, the
   operators of SystemVerilog assertions, and `$past`, `$stable`, `$changed`,
   `$rose`, `$fell`, `$onehot`, `$onehot0`, `$countones`. It may not name a
   DUT signal the checker has no port for, contain a semicolon, `disable iff`,
   a clocking event, `begin`/`end`, or any escape construct (`$finish`,
   `$fatal`, file or system calls, `force`/`release`, hierarchical names). Any
   property that spans two edges (`$past`, `$stable`, `$changed`, `$rose`,
   `$fell`, `|=>`) starts its antecedent with `$past(rst_n) &&` (lint rule
   P4). Start from the candidate's drafted property; change it only to make
   it the rule the module promises, and say so in `reason`.
   SystemVerilog's own words are not names the checker must declare: casts
   (`int'(x)`, `unsigned'(x)`, `signed'(x)`, `logic'(x)`, a width cast
   `N'(x)` with `N` a number or a parameter the checker has) and `inside`
   may be used. A module with no reset (`reset_sync`; the candidates'
   `reset` is null) has no `rst_n` to read: there the `$past(rst_n)` guard
   is not asked for - guard a two-edge property as its checker already does
   (an out-of-reset helper such as `edges_since_release`), which lint P4
   accepts.
9. **No duplicates.** A property whose text, with whitespace and parentheses
   ignored, is the body of an existing property or of another intended
   candidate is refused. Such a candidate is `already_checked`.
10. **The gate decides what is kept.** After the answer, the script lints the
    new checker, runs the module's full testbench on the real RTL with it
    bound, and refuses any property that fails lint, fails on the real RTL,
    has a cover the testbench never hits, or duplicates another. Refused
    properties are dropped and listed; the rest are kept. A property that
    fails on the real RTL is not proof of a bug - report what you expect in
    `reason` and let the designer read the failure.

## Restated candidates and anomalies

11. **Restate before you drop.** A candidate over a signal the checker has no
    port for can often be said over the ports it has: a registered copy
    (`x == $past(y)`, listed as a `past` candidate) is `$past(y)`, an edge
    detect is `$rose`/`$fell` of its source. The miner restates a copy
    itself where it can (the candidate's `note` says so). Where it did not
    and you can, give the restated property with the intended verdict and
    say in `reason` what stands for what. Never invent a signal or a
    checker-local model; if the rule cannot be said over the checker's
    ports and `$past`, leave the property empty.
12. **An anomaly is a near-rule and its breaks.** Each anomaly (`N1`, ...) is
    a rule that held on a large support but was broken on a few clocks; its
    `breaks` name the events (`E1`, ...), and each event has a window of the
    module's signals around the break in `ref/candidates.md`. Read every
    window. Judge what happened at the break against the module's promise,
    not against the mined rule. Three verdicts:
    - `legal_corner_case` - the break is legal behaviour; the mined rule is
      too strong. If a weaker rule does hold and the module promises it,
      you may give it as the property (with its fields); otherwise leave
      them empty, or name in `existing` the assertions that already check
      the weaker rule.
    - `unchecked_property` - the break shows something the module promises
      that no existing assertion checks (often what the module does in the
      break's case, not the mined rule). Give that property - never the
      mined rule the break fails, which the gate's testbench run would
      refuse when the testbench reaches the case.
    - `bug_candidate` - the break looks like a fault: the contract, the
      comments or the RTL's own intent say the module should not do what
      the window shows. Quote what it contradicts and name the event. It is
      listed for human review with the window; nothing is changed. Give no
      property. Be sure first: read the RTL path the window exercises, and
      prefer `legal_corner_case` when the behaviour follows from a documented
      choice.
13. **A break right after reset is still a break.** The anomaly says when
    every break is within a few clocks of a reset release; judge whether the
    module promises the rule from the first clock out of reset, and if not,
    the weaker property guards it (for instance with `$past(rst_n, 2)`).
    A break (and its event) marked "after an unsampled pulse on <signal> at
    VCD time <t>" follows an input or reset pulse that started and ended
    between two clock edges: no sample shows it, so the window looks as if
    the module moved with no cause, while the design may have acted on the
    pulse (an asynchronous reset does). `ref/quality.md` lists every such
    pulse. Judge the break with the pulse in mind; it is usually a
    `legal_corner_case` of the sampling, not a fault.
14. **The trace-quality report says what the traces never did.**
    `ref/quality.md` lists signals that never toggled, states never reached
    and input changes never seen in some state. A candidate that holds only
    because of such a gap is a `coincidence`; name the gap.
15. **Since: what `candidates.md` lists beside the candidates is not
    judged.** Its "Likely already checked" section (ids `L1`, ...) holds
    candidates a syntactic match found already said by a checker assertion
    (named there); they are not in the answer, and the candidates to judge
    are numbered `M1`, ... without gaps. Its "Definitions" line says which
    signals the checker cannot see were found to be functions of its ports;
    a candidate drafted with such a definition, or one clock later through a
    port that copies the signal, says "restated" in its note - judge it as
    the rule over the original signal, and treat the definition as holding
    only on the value combinations the traces reached. The port wishlist,
    the rare and unreached behaviour and the testbench-against-shadow
    differential are context: they may explain a coincidence (name them in
    the reason), but get no verdict.
    Since also: a "Likely already checked" row marked "implied" was proved
    implied by the assertions it names (with the checker's own helper
    signals) in every build the traces were made with; one marked "same
    text" is the syntactic match only. Its "Stimulus pace" section (ids
    `P1`, ...) holds candidates whose rule also holds on an input that
    drives the signal - most likely the stimulus's pace, not the design's;
    they are not in the answer either. A differential row now says what a
    direct test on the other kind's traces found ("broken at", "never
    exercised"). None of these gets a verdict.
    Since also: a "Likely already checked" row marked "implied but after an
    unsampled reset pulse" was proved implied on every edge but the one
    after a reset pulse no edge sampled (the checker's out-of-reset guard
    disarms that edge); the proofs also read the DUT's own reset values from
    its RTL. A restated draft that moves a signal back through a register
    the DUT resets asynchronously carries the checker's out-of-reset guard
    (`out_of_reset`, or its equivalent) so it says what was mined across such
    a pulse - keep that guard in the property you give. A definition marked
    "defined by its RTL expression" is the RTL's own expression, confirmed
    on every trace: it holds on every value, not only those reached. A trace
    named `testbench_<instance>` is the testbench's second instance of the
    module, with its own parameters.

## Traces from a cocotb suite (since)

16. **A module tested by a cocotb suite** (`reg_file`, `spi_slave`,
    `pmic_top`) has testbench traces from a slice of that suite - the tests
    `quality.md`'s section "The cocotb suite's slice" lists, not the whole
    suite - beside its shadow traces where it has a profile (`pmic_top` has
    none). The rest of the suite can break a rule these traces never did:
    judge every candidate against the module's promise, as always, and know
    that the gate runs the whole suite (rule 10), so a coincidence of the
    slice is refused there when another test reaches the case. `ref/tb/` is
    the suite's folder: its toplevel SystemVerilog file shows how the module
    is wired in it. For `pmic_top` the traces are its own scope - its ports,
    its wires between the blocks and its own registers, everything
    `pmic_top_sva` sees - and the gate runs the whole-supervisor suite
    (`tb/top/pmic_top`) with `pmic_top_sva` bound; the reset the traces count
    by is the synchronised `rst_n`, as in the checker. A trace named
    `system` or `system_<instance>` is the module's instance inside pmic_top's
    suite: the real supervisor drives it.
