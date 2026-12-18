# tools/trace_mining

Trace mining: it reads the waveforms of a module's passing runs and lists
**candidate invariants** - rules that no sampled clock of any run broke. No
AI is involved here: the same traces and thresholds give the same list every
time. Judging the list is someone else's job - the designer's, or the
`mine_traces` AI task (`ai/tasks/mine_traces/`, `make mine_traces`), whose
accepted rules become properties only after a deterministic gate.

A candidate is not a fact. A rule the stimulus never broke can be a
property of the design, or only a property of the stimulus: an input that
happened never to change while a counter sat at 3, a gap between two pulses
that the testbench always made the same length. The miner cannot tell the
two apart; it only says how often each rule was put to the test.

| File | What it is |
|---|---|
| `vcd.py` | a small streaming reader for the VCD files Verilator writes: the scope tree, and every variable's value at each rising clock edge as an assertion samples it |
| `capture.py` | runs the module's passing simulations with a VCD dumped and writes `traces.json`, the manifest the miner reads |
| `mine.py` | the miner: the templates over every trace, the pruning, the drafted properties; writes `candidates.json` and `candidates.md` |

## Where the traces come from

- **The module's own testbench** (`make -C sim tb_<module>`), run with
  `WAVES=1`. Every module testbench already dumps a VCD on `+WAVES`, and the
  build already carries `--trace`, so neither the testbench nor the RTL is
  touched: only the build folder is new.
- **The shadow harness's stimulus** (`tools/shadow`), where the module has a
  stimulus profile: seeded constrained-random inputs, resets in mid-run,
  thousands of clocks per seed. It is built as the harness builds it, with
  `VERILATOR_TRACE=1` for a VCD, and steps a stand-in model that leaves
  every output undefined, so nothing is compared - only the stimulus runs.

A trace is mined only from a run that passed: the testbench with verdict
PASS (or INCONCLUSIVE: every assertion held, a cover was not hit), the
harness with every seed run. A module with a cocotb testbench (`reg_file`,
`spi_slave`, `pmic_top`) has only its harness trace, where it has a profile.

The traces may be built with different parameter values - the harness's
profile often cuts a count shorter than the testbench does. The miner keeps
every trace's own values, and a rule must hold in each.

## What is sampled

From each VCD, the module's own scope: its ports, its internal named
signals and registers, and its parameters and localparams with the values
the run was built with. Child scopes - a bound checker, a submodule - are
left out. Each signal is read at every rising edge of the module's clock as
a concurrent assertion reads it: the value just before the edge, so a
register written on the edge is seen at the next one.

A clock is **counted** only when the reset is not asserted and no signal of
the module reads x or z. A next-clock rule is tested only on pairs of
counted clocks, as an assertion with `disable iff` on the reset is; a rule
that reads `$past` gets a `$past(rst_n)` guard in its drafted property for
the same reason. A rule that looks one clock ahead (`|=>`: `next`, `sticky`,
`changes_only_when`) gets the same guard on its antecedent, as lint rule P4
asks of every property that spans two edges.

## The templates

| Template | The rule | Over |
|---|---|---|
| `constant` | `x == K` | a signal that is not an input |
| `range` | `x <= K`, `x >= K` | a vector that is not an input, when the bound is not its full width |
| `onehot`, `onehot0` | `$onehot(x)`, `$onehot0(x)` | a vector |
| `eq`, `neq` | `x == y`, `x != y` | two signals of one width, not both inputs |
| `le` | `x <= y` | two vectors |
| `implies` | `a |-> b` on the same clock | two literals on different signals |
| `mutex` | `!(a && b)` | two 1-bit signals |
| `next` | `$past(rst_n) && a |=> b` | two literals; b not an input |
| `bounded_response` | `a |-> ##[1:N] b`, N the longest wait seen | two literals, each true on at most half the clocks; b not an input |
| `sticky` | `$past(rst_n) && a |=> a`: once true, true until reset | a literal |
| `changes_only_when` | `$past(rst_n) && !y |=> $stable(x)`: x changes only on the clock after y | a signal that is not an input, and a literal |
| `changes_with` | `($past(rst_n) && $changed(x)) |-> y` | the same |
| `counter_step` | every step of x is a hold, a +1 (wrapping) or a clear to 0 | a vector that is not an input |

A **literal** is a 1-bit signal, its negation, or `(v == S)` for a vector
`v` that takes at most `max_state_values` values - a state, or a small
count.

A constant is written as a parameter or localparam name when it is one: when
the traces were built with different parameter values and the constant
follows the name in each (a counter that saturates at 5 in one build and 4 in
another saturates at `TARGET`), or when it is a range's bound in every trace.
Otherwise it stays a number; when a name has the same value in every trace it
is noted beside the candidate, not written in. Width parameters (`*_W`,
`*WIDTH`) are never written in place of a value.

## The thresholds

All are options of `mine.py` (`MINE_OPTS="--min-support 20"` from `make`):

| Threshold | Default | Meaning |
|---|---:|---|
| `min_support` | 10 | counted clocks the antecedent (the literal, the relation's strict case, the counter's +1) must hold on, over all traces |
| `min_changes` | 5 | changes of a signal for an equality or stability rule over it |
| `min_distinct` | 3 | distinct values of a vector for a range rule |
| `max_state_values` | 8 | a vector with at most this many values gives `(v == S)` literals |
| `max_delay` | 8 | the longest wait of a bounded-response rule |
| `max_causes` | 2 | causes listed for one stability rule, the rarest first |
| `max_density` | 0.5 | a bounded-response literal true on more clocks than this share is too common to mean anything |

Each candidate carries its support - over all traces, and per trace - so a
rule that held on 12 clocks is not read like one that held on 8,000.

## What is pruned

Not listed, and counted in the output by reason:

- a rule over inputs alone: it describes the stimulus, not the design;
- a next or bounded rule whose consequent is an input: the design cannot
  cause it;
- a second name for the same value - a net seen from two scopes, or a
  signal always equal to another (the `eq` rule is listed once, and the
  second name is left out of every later template);
- the contrapositive twin of a listed implication, and an implication a ->
  b when !b -> c is listed and a and c never hold together (two values of
  one state);
- an implication a -> c when a -> b and b -> c are listed;
- a next rule a |=> b when a -> b holds and b is sticky, or when it follows
  through a same-clock implication and another next rule;
- a bounded rule that is already a same-clock or next rule;
- a cause of a stability rule implied by a rarer cause already listed.

The pruning is simple on purpose: it removes what is plainly implied by
another listed rule, not everything a solver would.

## Properties drafted

Each candidate carries its rule as a property body - what follows
`@(posedge clk) disable iff (!rst_n)` - and a cover, drafted mechanically
in the names the module's checker uses: the `.dut_x(x)` connections and
`.*` of its bind in `sva/bind_sva.sv`, and the parameter map of that bind.
A candidate over a signal the checker has no port for is listed as **not
expressible**, with the names it lacks: it cannot become a property without
a new `dut_` port, and adding ports to a checker is the designer's call,
never this flow's.

## Commands

From `verif_automation/`:

```
make contract                          the contracts (the ports and parameters capture reads)
make mine MODULE=pgood_gen             capture the traces, then mine them
make mine MODULE=pgood_gen SHADOW=0    the testbench trace only
make mine_again MODULE=pgood_gen MINE_OPTS="--min-support 20"
                                       mine the traces already captured again, other thresholds
```

or directly:

```
python3 tools/trace_mining/capture.py --module pgood_gen [--no-shadow] [--seed N] [--seeds N] [--cycles N]
python3 tools/trace_mining/mine.py --module pgood_gen [--min-support N ...]
python3 tools/trace_mining/vcd.py <file.vcd> [--scope a.b]
```

Output goes to `verif_automation/build/trace_mining/<module>/` (git-ignored):
`tb/` and `shadow/` (the builds and their VCDs), `traces.json`,
`candidates.json` and `candidates.md`. A capture and a mining of `pgood_gen`
take about 10 seconds.

## What it does not do

- It never decides that a rule is intended: support is not intent.
- It sees only what the traces reached. A state the stimulus never entered
  gives no rule, and a rule that holds only because a state was never
  entered is listed like any other - that is the coincidence the judge
  looks for.
- It tests a fixed set of templates over one or two signals; a rule over
  three signals at once, or over a window longer than `max_delay`, is not
  found.
- It reads Verilator's VCD only, at the edges of one clock.
