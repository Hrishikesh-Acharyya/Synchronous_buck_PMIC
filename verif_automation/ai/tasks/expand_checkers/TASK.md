# Task: expand one module's checker to cover its contract

Each module of a hardware design states its contract in its file header and
on its ports and parameters. Its checker (a SystemVerilog assertion module,
bound to it) is meant to check that contract. Your job is to read the
contract clause by clause, find which clauses the checker already checks,
and **add the checks that are missing**.

The rules above are binding. Read them first.

## What you are given

- Your working folder holds:
  - `ref/contract/<module>.json` and `<module>.md` - the module's contract:
    its description, parameters and ports, never its body.
    `ref/contract/pmic_types_pkg.md` holds the package's constants.
    Read-only.
  - `ref/sva/` - the module's existing checker, the shared helpers
    `sva_pkg.sv`, `template_sva.sv` and `bind_sva.sv`. Read-only.
  - `ref/tb/` - the module's testbench. Read-only; use it to see what the
    stimulus does and what it never drives.
  - `ref/lint_RULES.md` - the house lint rules; the new file must pass them
    (the gate runs the linter).
  - `out/sva/{checker}` - a copy of the checker, the only file you extend.
  - `out/` - the only place you may write.
- You cannot see the RTL and you cannot run anything. The script that called
  you builds and simulates what you write, and tells you if it fails.

## What to do

1. List the contract's clauses: each sentence of the description, and each
   port or parameter description, that promises behaviour. Give each an id
   (`C1`, `C2`, ...) and quote its text exactly. A description that only
   names a signal ("synchronised raw PWM") is not a clause.
2. For each clause, find the existing assertions that would fail if the
   clause were broken. A clause is `already_checked` only when such an
   assertion exists; name it.
3. For each clause that is not checked, decide:
   - `added` - you add one PAC group for it (rule 8) in the
     Contract-extracted checkers section, reading only the checker's ports;
   - `needs_stimulus` - a check could be written, but the testbench never
     reaches its antecedent, so its cover would stay at zero;
   - `needs_dut_port` - the clause needs a signal the checker does not have;
   - `scoreboard` - the checker's own header hands it to a scoreboard;
   - `cross_module` - it is about another module, or about the wiring of
     several, and belongs in another checker;
   - `static` - it is an elaboration-time fact (widths, parameter limits);
   - `untestable` - it cannot be checked by a clocked assertion here, with
     the reason.
4. Add the new groups to `out/sva/{checker}` - it is already a copy of the
   checker: add to it in place with the Edit tool, do not retype it. They go
   in a section of their own, kept apart from the designer's handwritten
   groups and from any gap-closure groups (the ones under a
   `// Gap closure: ...` line): below the last existing group, whichever
   kind it is, and directly above `endmodule`. Open the section with this
   banner, once, and put every new helper, property, assertion and cover
   below it; the gate looks for the banner, its form and its place. If the
   checker already has a `Section: CONTRACT-EXTRACTED CHECKERS` banner from
   an earlier run, leave it where it is: it is an existing line, and your
   section still opens with a new banner of its own, below every existing
   line (the earlier section included). The gate judges only the banner you
   add, and you add exactly one:

   ```
   /*
   ////////////////////////////////////////////////////////////////////////////////

   Section: CONTRACT-EXTRACTED CHECKERS
            Clauses <ids> of the <module> contract, as make contract extracts
            it from the module header, parameters and ports. Added by the
            expand_checkers task; everything above this banner - the
            handwritten groups and the gap-closure groups - is unchanged.

   ////////////////////////////////////////////////////////////////////////////////
   */
   ```

   Write each group the way the checker's own groups are written (rule 8):
   - a `Purpose: PAC(Property, Assertion, Cover) Group <n> (contract clause
     <id>):` block, `<n>` continuing the file's numbering after its last
     group, the text indented under `Purpose:`; it opens with the claim -
     as a lead sentence in capitals (`TRIP DECODE.`) where the file's own
     groups lead that way - quotes the clause, says which existing groups
     miss it and how a wrong design fails it, and ends with what the covers
     show;
   - then `property p_<claim>;`, a blank line, the clocked body, a blank
     line, `endproperty`; `a_<claim>: assert property (p_<claim>)` with an
     `else begin` / `end` that calls
     `sva_pkg::note_failure($sformatf("a_<claim>: <what was seen>", ...))`
     with blank lines inside, as the file's own assertions do; the covers
     after the assertions (`c_<claim>` on the antecedent);
   - and a closing rule block (`/*`, 80 slashes, `*/`) after the group. The
     lint's PAC group is the stretch between two rule lines, and each
     assertion's cover must be inside its own group.
   - One claim, one group: a clause gets its own group, and one assertion
     that checks several clauses names them all in the heading. A second
     clause that mirrors the first (the soft-start window beside the run
     window) gets its own group that says so (`Group 9 for the soft-start
     window: ...`), as the file's own groups do. Covers that only show a
     scenario was reached, with no assertion, go in a cover-only group whose
     Purpose says so.
   - Checker-local helpers go at the top of the section, below the banner,
     each declared under a `// <name>: <what it tracks, and why>` comment with
     continuation lines aligned under the text, and every `always` block
     starts with its `Purpose:` / `---` block. Use the file's own
     indentation (two or four spaces) and naming (`model_...` for a
     reference built from the ports).
5. Verilator warnings are errors here: no unused signal or unused bits.
   Declare checker variables plainly and give them their reset value in the
   reset branch of their `always` block - a declaration with an initial value
   that an `always` block also assigns is PROCASSINIT, an error here. Keep the
   checker's layout, comments and naming, and the house lint rules.
6. If the checker already checks every clause, change nothing and say so:
   every clause `already_checked` (or another status that is not `added`),
   each naming the labels that check it.
7. Answer in the structured form. Do not summarise outside it.

## The module

`<module>`. Its checker is `ref/sva/{checker}`; {testbench}

## The contract

{contract}
