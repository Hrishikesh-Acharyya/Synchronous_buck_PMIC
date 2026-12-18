# Rules for the shadow-model agent

These rules are part of every prompt the agent is given, and most of them are
also enforced by the run script (`ai/scripts/shadow_model.py`), by the
permission settings it generates and by the model checks
(`tools/shadow/model_check.py`) - not only asked for. A run that breaks a rule
the script can check is rejected and its output is not used.

## What the agent may see

1. **The contract, and nothing of the design.** The agent is given the
   module's contract as `make contract` extracts it - the file header, the
   parameters and the ports, never the body - the package's constants, the
   harness API (`ref/API.md`), the unit's interface as the harness built it
   (`ref/interface.json`: parameter values, port widths, clock and reset) and
   the stimulus profile. It is **not** given the RTL, the module's checker or
   its testbench, so the model it writes is independent of them and cannot
   copy their mistakes. The permission settings deny every read of
   `rtl-systemverilog/`, `rtl-verilog/`, `sva/`, `tb/`, `sim/`, the
   repository's other folders, the other scratch runs and this run's own
   harness build (which holds code generated from the RTL). The run script
   writes the settings file for each run; it is kept in the run record.
2. **One module at a time.** Only that module's contract is in the workspace.

## What the agent may write

3. **One file: `out/models/<unit>_model.py`.** Every other path is refused by
   the permission settings, and the gate refuses a run that wrote anything
   else.
4. **The model is plain computation.** It defines `ShadowModel` with the API
   in `ref/API.md`, imports only `math`, `itertools`, `collections`,
   `dataclasses`, `enum`, `typing`, `functools` or `operator`, and does no
   file or network I/O, starts no process, evaluates no text as code, uses no
   dunder name or attribute but `__init__`, and names no path into the
   repository. The gate parses the file and refuses any of these; it then
   imports the model in a separate, isolated interpreter and steps it before
   the harness runs it.
5. **Nothing in the repository changes during the run.** Everything happens
   in a scratch folder. The script hashes the RTL, checkers and testbenches
   before the first request and after every one; any difference ends the
   run. **The RTL is never edited**, not even to fix a bug the model finds:
   it stays the specification until the designer decides.

## What the model must be

6. **From the contract alone.** Each behaviour the model computes comes from
   a clause of the contract - a sentence of the description, or a port or
   parameter description that promises behaviour - and the answer lists
   every clause it modelled with its exact text. Where the contract leaves an
   output undefined (a value during reset that it never states, a cycle it
   leaves open), the model returns `None` for that output on that clock,
   and the clause is listed as `left_undefined`; it does not guess.
7. **Cycle-accurate at the ports.** The model is stepped once per rising
   clock edge with the inputs the unit sampled at that edge, and returns
   every output as the unit shows it just after that edge (`ref/API.md`,
   "Timing"). Every output it does not return as `None` is compared on every
   clock.

## What decides

8. **The simulator is the judge.** The harness runs the model beside the real
   RTL for the configured seeds and clocks, compares every output on every
   clock, and reports every difference - a divergence - grouped into classes.
9. **Every divergence is explained.** After a run, each divergence class is
   one of:
   - `model_error` - the model is wrong: the agent fixes the model, and the
     class must be gone on the next run;
   - `design_bug` - the RTL breaks a clause of the contract: the agent cites
     the clause (its id and exact text) and says how the RTL's values break
     it;
   - `contract_ambiguity` - the contract can be read both ways: the agent
     quotes the unclear text exactly and says which reading the RTL took.
   A class that is still diverging and is not classified `design_bug` or
   `contract_ambiguity` fails the gate. A `design_bug` or
   `contract_ambiguity` is a candidate change request for the designer,
   listed in the run's summary; nothing is changed because of it.
10. **The answer must match the run.** Clause texts are quoted exactly from
    the contract; a cited clause exists in the answer; a quoted ambiguity is
    in the contract. The gate checks each of these.
11. **Everything is logged.** The prompt, the raw answer, the model, every
    harness run's divergences and every gate result are kept in
    `evidence/ai_runs/` - rejected runs the same as accepted ones.
