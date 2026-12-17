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
   - `added` - you add one PAC group for it (rule 8) in the expansion
     section, reading only the checker's ports;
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
   checker: add to it in place with the Edit tool, do not retype it. Start
   the section with exactly one comment line
   `// Contract expansion: clauses <ids> of the <module> contract`, below the
   last existing group and above `endmodule`; the gate looks for it.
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
