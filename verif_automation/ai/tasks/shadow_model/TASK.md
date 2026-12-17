# Task: write an independent model of one module from its contract

A hardware module states its contract in its file header and on its ports
and parameters. Your job is to write a **shadow model** of the module: a
small Python class that predicts, clock by clock, every output the module
shows, computed from the contract alone. A harness runs your model beside
the real design with constrained-random stimulus and compares every output
on every clock. Where they differ, one of the two is wrong, and finding out
which is the point.

The rules above are binding. Read them first.

## What you are given

- Your working folder holds:
  - `ref/contract/<unit>.json` and `<unit>.md` - the module's contract: its
    description, parameters and ports, never its body.
    `ref/contract/pmic_types_pkg.md` holds the package's constants.
  - `ref/API.md` - the model API and the harness's timing. Follow it exactly.
  - `ref/interface.json` - the unit as the harness builds it: the parameter
    values your model's constructor will be given, the width of every input
    and output, the clock (never passed to the model) and the reset.
  - `ref/profile.json` - the stimulus profile: how the harness drives each
    input (empty when the unit has none).
  - after a harness run: `ref/divergences.md` - every class of divergence
    with examples, and `ref/previous_answer.json` - your last answer.
  - `out/` - the only place you may write.
- You cannot see the RTL, the checker or the testbench, and you cannot run
  anything. The script that called you runs the model and tells you what
  happened.

## What to do

1. List the contract's clauses: each sentence of the description, and each
   port or parameter description, that promises behaviour. Give each an id
   (`C1`, `C2`, ...) and quote its text exactly as it is in the contract.
   A description that only names a signal ("synchronised raw PWM") is not a
   clause.
2. For each clause, decide:
   - `modelled` - the model computes it; say how in `how`;
   - `left_undefined` - the contract leaves the behaviour open, so the model
     returns `None` for the outputs and clocks concerned; say which;
   - `not_modelled` - it is not visible at the ports on a clock edge (an
     elaboration fact, a timing or analog claim), with the reason.
3. Write `out/models/<unit>_model.py`: the class `ShadowModel` of
   `ref/API.md`, with a file header in the house style (`# Filename:`,
   `# File Description:` saying it was written from the contract alone,
   `# Global variables:`) and a `Purpose:` docstring on the class and every
   method. Comment each piece of state with the clause it serves.
4. Leave `divergences` empty on the first request. When you are shown a
   harness run, give one entry for **every** divergence class in
   `ref/divergences.md`:
   - `model_error` - your model is wrong. Fix the model in `out/` with Edit;
     the class must be gone on the next run.
   - `design_bug` - the RTL breaks a clause: `clause` is its id,
     `contract_text` its exact text, and `explanation` says which values,
     on which clocks, break it.
   - `contract_ambiguity` - the contract can be read both ways:
     `contract_text` quotes the unclear words exactly, `clause` the clause
     they belong to, and `explanation` gives both readings and the one the
     RTL took.
   Never change the model only to agree with the RTL: a model that copies
   whatever the RTL did tests nothing. Change it when the contract, read
   again, says the model was wrong.
5. Every answer replaces the one before: list every clause again, and every
   divergence class of the last run.
6. Answer in the structured form. Do not summarise outside it.

## The unit

`<unit>`.

## The model API

{api}

## The unit as built

```json
{interface}
```

## The stimulus profile

```json
{profile}
```

## The contract

{contract}
