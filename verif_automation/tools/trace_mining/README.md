# tools/trace_mining

Trace mining: it reads the waveforms of a module's passing runs and lists
**candidate invariants** - rules that no sampled clock of any run broke - and
**anomalies** - rules that held on a large support but broke a few times,
each break kept with a window of the signals around it. No AI is involved
here: the same traces and thresholds give the same lists every time. Judging the list is someone else's job - the designer's, or the
`mine_traces` AI task (`ai/tasks/mine_traces/`, `make mine_traces`), whose
accepted rules become properties only after a deterministic gate.

A candidate is not a fact. A rule the stimulus never broke can be a
property of the design, or only a property of the stimulus: an input that
happened never to change while a counter sat at 3, a gap between two pulses
that the testbench always made the same length. The miner cannot tell the
two apart; it only says how often each rule was put to the test.

An anomaly is the other side of the same idea. A shape that "should not
change" - a signal that is quiet but for one pulse, a counter that steps by
one but once by two, a value that moved with no input moving, a state
transition seen once in a hundred thousand clocks - is where a legal corner
case, a property nobody checks, or a fault shows. The miner cannot tell
which; it shows the break.

| File | What it is |
|---|---|
| `vcd.py` | a small streaming reader for the VCD files Verilator writes: the scope tree, and every variable's value at each rising clock edge as an assertion samples it |
| `capture.py` | runs the module's passing simulations with a VCD dumped, in rounds until the traces saturate, and writes `traces.json` (the manifest the miner reads), `quality.json` and `quality.md` |
| `quality.py` | the trace-quality measure: what each signal and state register reached, which features each round added, what the traces cannot speak about |
| `mine.py` | the miner: the templates over every trace, the near-rules and their breaks, the pruning, the drafted properties; writes `candidates.json` and `candidates.md` |
| `implied.py` | since: whether a candidate is already implied by the checker's assertions, decided by logic (binary decision diagrams over every value of every signal at every clock the candidate reaches); also evaluates a drafted property on sampled traces, for the differential |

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
Since: those three have testbench traces from their cocotb suites too (the
next section, "The cocotb suites and the real system").

The traces may be built with different parameter values - the harness's
profile often cuts a count shorter than the testbench does. The miner keeps
every trace's own values, and a rule must hold in each.
A parameter can also set a signal's width (`max_on_counts` is 3 bits in
`soft_start`'s testbench build and 7 in its shadow build): every template
reads each trace's own widths, `quality.md`'s Width column and
`candidates.md`'s signal list give every build's width, and a drafted
property writes a constant of such a signal unsized (`24`, not `3'd24`) -
never a sized literal too narrow for its value.

## The cocotb suites and the real system (since)

Since: the modules a cocotb suite tests are captured from that suite too.
`reg_file` and `spi_slave` from the host-interface suite
(`tb/telemetry/host_if`, `make -C sim tb_host_if`), `pmic_top` from the
whole-supervisor suite (`tb/top/pmic_top`, `make -C sim tb_top_cocotb`:
pmic_top's own target, `tb_top`, is the plain-Verilog integration testbench,
which binds no checker). The suite runs through its sim target exactly as
`make -C sim` runs it - `run_cocotb.sh`, the same sources, flags and bound
checkers, the verdict from `result.tsv` (PASS or INCONCLUSIVE, and every test
asked for ran) - with three things added from the environment, all of them
cocotb's own make variables: `VERILATOR_TRACE=1` (cocotb's Verilator flow
adds `--trace` and writes `dump.vcd`), `COMPILE_ARGS` naming a Verilator
configuration file (`tb/trace_scope.vlt` in the build) that traces only the
module's own scopes, and `TESTCASE`, the tests to run. `RANDOM_SEED` is the
seed. No testbench, suite Makefile, checker or RTL file is edited.

- **Scope.** The VCD holds the module's instance under the suite's toplevel
  (`host_if_wrapper.u_reg_file`, `host_if_wrapper.u_spi_slave`,
  `pmic_top_harness.u_dut`), its bound checker (`u_sva`, which the prover
  reads its parameters from) and the packages; nothing else of the build.
  For `pmic_top` the instance and its checker are traced one level each
  (`tracing_on -levels 1`): its own ports, wires and registers - every signal
  `pmic_top_sva` can see - and not the blocks below it, which would make the
  VCD about four times larger.
- **A slice of the suite.** The whole suites are far longer than a trace can
  be mined over: host_if's 102 tests run about 18 million clocks, pmic_top's
  about 100 million (a board event costs milliseconds of simulated time). The
  first testbench trace runs a slice - `capture.py`'s `COCOTB_SUITES` holds
  the defaults, the `--cocotb-*` options (from make, `CAPTURE_OPTS=`) change
  them, and `quality.md`'s section "The cocotb suite's slice" records which:

  | Option | host_if default | pmic_top default | Meaning |
  |---|---|---|---|
  | `--cocotb-tests` | the 38 directed tests of at most about 1.1 ms of simulated time in a full run (about 0.86 million clocks) | `reset_is_safe`, `power_up_to_run_and_pgood`, `pwm_passed_and_capped`, `overcurrent_hiccup_and_retry`, `spi_pause_shorter_than_timeout` (about 5.2 million clocks) | the first trace's directed tests: a comma-separated list, `default`, or `all` (every test but random_walk) |
  | `--cocotb-events` | 30 | 0 | random_walk's events in the first trace (0: no random_walk) |
  | `--cocotb-rerun-events` | 60 | 0 | each later round's trace: random_walk alone with a new seed and this many events (0: no reruns) |
  | `--cocotb-checkers` | all | all | pmic_top's `CHECKERS`: `all`, as the sim flow builds it, or `top`, `pmic_top_sva` alone (about ten times faster) |

  A name the suite's test module does not define is left out and listed.
  The first trace is not counted against `max_clocks` (its size is the
  slice's), so the shadow rounds and the reruns still run; they are counted
  as before. What the tests left out reach is not in the traces, so a rule
  they would break can be listed: the gate (below) runs the whole suite.
- **The traces are testbench traces.** They are of the `testbench` kind, as
  a SystemVerilog testbench's are (the differential compares them with the
  shadow traces), and the first is the build the prover reads the bound
  checker's parameter values from. `reg_file` and `spi_slave` keep their
  shadow traces beside them; `pmic_top` has no shadow profile, so its
  traces are the suite's alone.
- **pmic_top's reset.** Its reset pin `rst_n_pin` is asynchronous; its
  checker, like every block, reads the synchronised `rst_n`
  (`reset_sync`'s output), so the miner counts a clock by `rst_n`, and a
  drafted property's `$past(rst_n)` guard is the checker's own.
- **The module in the real system (`--in-system`).** Opt-in, for any block
  pmic_top instances (`make mine MODULE=supervisor CAPTURE_OPTS=--in-system`):
  after the rounds, one run of pmic_top's suite slice, every checker bound,
  traces each of pmic_top's instances of the module (the first
  `--in-system-max`, default 4, in pmic_top's order; `--in-system-tests`
  changes the tests) with everything below it. Each instance is a trace of
  its own - the first named `system`, each other `system_<instance>` - of the
  testbench kind, with its own parameter values, so what the rest of the
  supervisor does to the block feeds the block's own mining. Without the
  option nothing changes for any module.

## How long the traces are: saturation

A rule mined from too little stimulus is a coincidence. So `capture.py`
runs in rounds: the testbench once (again each round, with a new seed, when
its stimulus is random), then the shadow stimulus with the profile's own
seeds and length, then fresh seeds with twice the clocks per seed each round
(up to `max_seed_cycles`). After each round it counts the **features** the
traces reached: every value of each signal of up to 4 bits and of each state
register, the smallest and largest value of a wider one, every rise and fall
of each bit, every step of each register, every pair of values of two 1-bit
signals, every value of a register beside every value of a 1-bit signal, and
every rise and fall of a 1-bit signal at every value of a register. It stops
when `patience` rounds in a row add no feature, or at `rounds` shadow
rounds, or at `max_clocks` in all, and records which and when.

| Option (`CAPTURE_OPTS=` from make) | Default | Meaning |
|---|---:|---|
| `--rounds` | 8 | most shadow rounds |
| `--patience` | 2 | rounds in a row with no new feature that stop it |
| `--grow` | 2 | each round's clocks per seed, times the last round's |
| `--max-seed-cycles` | 32000 | most clocks per seed |
| `--max-clocks` | 600000 | most clocks in all |
| `--no-saturate` | | one round of each, as before |

`quality.md` then says, per module: the clocks per trace and in all, the
resets in mid-run, every signal's values, changes and change rate per trace,
every state register (found from an enum type, a name like `state`, or a
small register of a few values) with the values and steps it reached and the
declared states it never reached, each round's new features, and **what the
traces cannot speak about**: signals that never toggled, bits stuck, states
never reached, an input that never rose or fell while a register held a
value it reached otherwise, inputs the shadow stimulus never moved, and
what only the testbench reached.
Of those registers only the state machines - an enum, a register assigned
two or more of the module's localparams, or a name like `state`, `st`,
`fsm`, `next_state` - get the miner's `transitions` and `encoding`
templates; a small register found only by its size (a count such as
`max_on_counts`, a data register) is measured here but read as no state
machine, so its ordinary steps are not transition anomalies. What only the
testbench reached, and what only the shadow stimulus reached, lists only a
value, extreme or step that no trace of the other kind holds at all,
checked against that kind's samples - an extreme inside the other kind's
range is not listed. `quality.md` also lists every **pulse no clock edge
sampled** (below). A rule that holds only because of such a
gap is the coincidence the judge looks for; the gap is also where a shadow
profile is too weak.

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
the same reason.

Edge sampling cannot see a pulse that starts and ends between two rising
edges: both edges sample the same value. The supervisor and reset_sync
testbenches pulse `rst_n` a quarter-period after an edge on purpose. The VCD
reader therefore watches the module's inputs and its reset between edges
and keeps every such pulse - its signal, the value it took, its VCD times
and the clock after it. `quality.md` and `candidates.md` list them, and an
anomaly's break or event within `window` clocks after one is marked "after
an unsampled pulse on <signal> at VCD time <t>": the window then shows a
change with no sampled cause that the pulse may explain. A rule that looks one clock ahead (`|=>`: `next`, `sticky`,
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
| `bounded_response` | `a |-> ##[1:N] b`, N the longest wait seen (the loosest bound), drafted as a `$past` chain | two literals, each true on at most half the clocks; b not an input |
| `not_before` | b never within N-1 clocks of a, N the shortest wait (the tightest), beside a bounded response of the same pair | the same |
| `eventually` | every a met its b before the reset or the trace's end, some waits past `max_delay`; not drafted past 16 clocks | the same; b not an input's copy or edge |
| `sticky` | `$past(rst_n) && a |=> a`: once true, true until reset | a literal |
| `holds_until` | `$past(rst_n) && a && !b |=> a`: a ends only on the clock after b | a 1-bit signal that is not an input, or its negation, and a literal |
| `changes_only_when` | `$past(rst_n) && !y |=> $stable(x)`: x changes only on the clock after y | a signal that is not an input, and a literal |
| `changes_with` | `($past(rst_n) && $changed(x)) |-> y` | the same |
| `changes_need_input` | x changes only within D clocks of a change of some input, D the smallest that holds | a signal that is not an input |
| `past` | `x == $past(y)`, `$rose(y)`, `$fell(y)` or `$changed(y)`: a registered copy or an edge detect | a signal that is not an input, and another of its width |
| `pulse_width` | x is high at most N clocks at a time, or at least M (N, M up to `max_delay`) | a 1-bit signal that is not an input |
| `min_gap` | x stays low at least M clocks between pulses | the same |
| `onehot_group` | `$onehot0({a, b, c})`, or `$onehot` when one is always high | three or more 1-bit signals, pairwise mutex |
| `encoding` | `v inside {...}`: the values a state register took, when they are not a run | a state register (a state machine, as above) |
| `counter_step` | every step of x is one of hold, +1, -1, clear to 0 - the set seen | a vector that is not an input |
| `counter_bound` | from its largest value (a parameter, where one names it) the count only holds or clears: it saturates (since also: or returns to its least value; and the rule says whether it **saturates** - it holds at the bound on a clock it would otherwise have counted - **wraps** - it leaves for 0 or its least value on every such clock, or steps past an all-ones bound to 0 by +1 - or only **tops out**, when the traces cannot tell) | a counting vector |
| `transitions` | a state register moves only along the steps seen | a state register that is not a counter (a state machine, as above) |
| `recurs` | since: b holds at least once in every N consecutive clocks, N the longest wait to b from any clock (2 to `max_delay`) | a literal on a signal that is not an input |
| `implies_and` | since: `(a && b) |-> c` on the same clock, where neither a nor b alone gives c; one rule per clause (a rule and its contrapositive are one); a family over several values of one vector merged as `(v inside {...})` | three literals on three signals, c not an input's |
| `next_and` | since: `$past(rst_n) && (a && b) |=> c`, where neither alone gives c (c may be on a's or b's signal: a state's successor under a condition) | the same |
| `offset` | since: `x == y + K` or `x == y - K`, K a nonzero constant or a parameter it follows, as integers | two vectors, x not an input |
| `sum` | since: `x == y + z` or `x == y - z`, as integers | three vectors, x not an input |
| `cond_const` | since: `L |-> (x == K)` for a vector of more values than a state literal takes | a wide vector and a literal on another signal |
| `cond_eq` | since: `L |-> (x == y)` where `x == y` does not always hold | two vectors of one width and a literal |
| `cond_load` | since: `$past(rst_n) && L |=> (x == $past(y))`: x loads y on the clock after L | the same, y may be an input |
| `change_follows` | since: x changes only k clocks after a change of y (k 0 to `max_delay`, the smallest), "and after every one" when every change of y is followed too | a signal that is not an input and another |
| `after_reset` | since: L holds on the first N clocks after every reset release (N at least 2, drafted up to 16) | a literal on a signal that is not an input |
| `cond_step` | since: `$past(rst_n) && L |=> (x == $past(x) + 1'b1)`, L a literal or the conjunction of two: the condition under which x counts ("or 0" where it also clears under L at its bound, listed only when no pure count condition holds) | a vector that is not an input |
| `past` (since also) | `x == $past(y, k)` for k 2 to 4, where no relation one clock back holds: a synchronizer's or delay line's later stage | as above |

A **literal** is a 1-bit signal, its negation, or `(v == S)` for a vector
`v` that takes at most `max_state_values` values - a state, or a small
count - or a **threshold** against a parameter, `(v < P - d)` for d 0 to 2
or `(v >= P - d)` for d 1 and 2, for a vector that is not an input and whose
largest value is the parameter `P` in every trace (a count's bound). So a
rule that holds while a count is below its bound comes out in the
parameter's terms (`(qualify_counter < PGOOD_DELAY_CYCLES - 1) |=> !PGOOD`),
and the same rule on the count's fixed values - which holds only for the
parameter values the traces were built with - is pruned as implied through
it.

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
| `near_max_breaks` | 3 | the most break episodes (runs of consecutive broken clocks) a near-rule may have; 0 turns anomalies off |
| `near_max_rate` | 0.01 | the largest share of a near-rule's support its break episodes may be |
| `near_min_support` | 50 | the least support a near-rule needs |
| `window` | 8 | clocks shown before and after each break |
| `reset_window` | 2 | a break this many clocks or fewer after a reset release is marked right after reset |
| `max_anomalies` | 60 | the most anomalies listed, the most telling first |
| `near_per_event` | 8 | the most anomalies listed for one event |
| `max_triples` | 40 | since: the most three-signal rules listed per template (`implies_and`, `next_and`), those over signals the checker sees first, each consequent's best in turn |

Each candidate carries its support - over all traces, and per trace - so a
rule that held on 12 clocks is not read like one that held on 8,000.

## Anomalies

Every template above is also tested as a **near-rule**: when its rule
breaks on at most `near_max_breaks` episodes, at a rate below
`near_max_rate`, with a support of at least `near_min_support`, it is kept
as an anomaly instead of dropped. For a same-clock implication the
antecedent must have held, and the consequent failed, often enough
elsewhere that the breaks stand out. The shapes that matter most are the
"should not change" ones, and they are listed first:

- a signal quiet but for a few pulses or glitches (`constant`);
- a change with no cause - a value that moved without the cause it has
  everywhere else (`changes_only_when`, `changes_with`, `holds_until`), or
  with no input moving for `max_delay` clocks before (`changes_need_input`);
- a sticky signal that fell out of reset;
- a counter step outside its usual set - a step of more than one, a load, a
  rare -1 (`counter_step`), a step out of its bound (`counter_bound`);
- a state step seen only once or twice (`transitions`: "never steps a ->
  b");
- a registered copy or edge detect that disagreed once (`past`);
- a pulse longer, or a gap shorter, than all the rest;
- then equalities, one-hot, mutexes, next-clock rules, implications and
  bounded responses broken a few times.

Every break is kept: its trace, clock, VCD time and how many clocks after
the last reset release - and, when it comes within `window` clocks after a
pulse no edge sampled, that pulse ("after an unsampled pulse on rst_n at
VCD time 3295000"). Breaks of different near-rules within two clocks of
each other are one **event**, and each event has a **window**: every
signal of the module (or, past 16 signals, those involved, the state
registers and the inputs), `window` clocks before to `window` clocks after,
the break at `*0`, `R` on clocks in reset. A near-rule broken only within
`reset_window` clocks of a reset release says so. A same-clock candidate
also tested on the clocks inside reset (with no signal at x) says how many
of them broke it.

The drafted property of an anomaly is the rule as mined - the one the break
fails. It is never a property to add as it stands: the judge reads the
window and writes the property the break shows, if there is one.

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
- a cause of a stability rule implied by a rarer cause already listed;
- a rule over an input and its registered copies and edge detects alone (a
  `past` relation and the stimulus imply it), the relation itself kept;
- a numeric rule on a count's fixed value implied through a threshold rule;
- an implication whose consequent is weaker than that of another listed
  implication with the same antecedent;
- a holds-until rule that a listed changes-only-when rule already says;
- a mutex inside a listed one-hot group;
- a not-before rule with no bounded response beside it, a pulse's least
  width or a gap's least length past `max_delay` (the stimulus's pace);
- an anomaly past `max_anomalies`, or past `near_per_event` on its events.

Since, also not listed, and counted the same way:

- a bounded response, or an eventually rule, whose consequent comes within
  the bound from any clock at all (a free-running timebase answers every
  antecedent): the antecedent plays no part, and the consequent's
  recurrence is listed once instead (`recurs`);
- an eventually rule from a configuration input held at a value for long
  stretches (every clock of the stretch starts a wait);
- a three-signal rule past `max_triples`, one of a family merged over a
  set of values, or one over an input's registered copy or a value of a
  wide input vector (a data or configuration word); a literal the same as
  another (each implies the other) stands in a three-signal rule only once;
- a startup rule (`after_reset`) on a signal that is not an output, implied
  by another listed for as long.
- a per-value step of a count, `(v == k) && b |=> (v == k + 1)`, whose
  clocks a listed `cond_step` rule covers; a recurrence of a counting
  vector's value (its steps say it); a three-signal rule over a signal
  defined over the checker's ports (it is a rule over those signals).

`implies_and` and `next_and` are also tested as near-rules (since): broken
on at most `near_max_breaks` clocks with a support of `near_min_support`,
where no pair rule, exact or near, already gives the consequent - a change
that should not have happened under a condition. They are listed with the
other anomalies, after every older template.

Since also: the relations through arithmetic and under a condition
(`offset`, `sum`, `cond_const`, `cond_eq`, `cond_load`) are near-rules too -
a difference that is one constant but for a few clocks, a register that
loads its source but once does not; for a condition, only the one with the
fewest misses, and only where no condition gives the relation exactly. And
`change_follows` is a near-rule at the smallest lag (0 to `max_delay`) at
which only a few changes of x come with no change of y that many clocks
before (it was lag 0 only).

The pruning is simple on purpose: it removes what is plainly implied by
another listed rule, not everything a solver would.

## Definitions, and rules restated with them (since)

A signal the checker has no port for is often a plain function of signals
it has: `currently_faulted` is the OR of four fault lines, `target_clks` is
`ASSERT_CLKS` or `RELEASE_CLKS` by `flag_in`. The miner looks for the
smallest set of one to four signals the checker sees (1-bit, or vectors of
at most `max_state_values` values) that determines such a signal on every
counted clock - its value a number the same in every trace, or a parameter
it follows in every build - and writes the function as a cover of the
value combinations seen (each cube grown against the combinations that give
another value, so a combination never reached is a don't-care) or, for a
vector, a chain of `? :`. `candidates.md` lists the definitions; every
candidate and anomaly over such a signal is drafted with the function in
its place, its note saying so and that the definition holds on the
combinations the traces reached. A signal the checker cannot see whose
value a port it can see shows one clock later (`state_out ==
$past(next_state)`, also when the only breaks follow a reset pulse no edge
sampled) gets its rules drafted one clock later: that port in its place,
every other signal as `$past` of itself, and `$past(rst_n)` in the guard.
An edge detect the checker cannot see (`pwm_fall == $fell(pwm_sync)`,
`hiccup_entry == $rose(hiccup_active)`) is written as `$rose`, `$fell` or
`$changed` of its source in every other rule over it, with `$past(rst_n)`
in the guard, as a registered copy is written as `$past` of its source; a
copy two to four clocks back is written as `$past(y, k)`, the guard reaching
k clocks back.

## Beside the candidates (since)

`candidates.json` and `candidates.md` also carry, none of it judged:

- **likely already checked** (`likely_checked`, ids `L1`, ...): candidates
  that an assertion of the module's checker already says, by a syntactic
  check on normalized text - no reset guard, sized numbers as decimals, an
  enum state name as its value, no outer parentheses - the same body, or
  the same operator with a stronger antecedent (the assertion's antecedent
  conjuncts among the candidate's) and a weaker consequent (the candidate's
  consequent conjuncts among the assertion's), a mutex read as an
  implication, a contrapositive; `|=>` also compares as `$past` of its
  antecedent with `|->`. Each names the assertions. They are listed apart,
  in a collapsed section, and the rest are numbered again from `M1`.
  Since also, by logic first (`implied.py`): the checker is read whole -
  its assertions, and its own helper signals (`assign` and `always_comb`
  wires such as `latch_live`, `always_ff` models such as `out_of_reset`,
  `pwm_sync_q` or a clean-cycle count, substituted by their definitions) -
  and a candidate is moved, `checked_how` "implied", when no assignment of
  values to every signal at every clock it reaches satisfies the
  assertions and breaks it. The proof is sound and never complete: every
  signal is free over its full width (nothing is taken from the traces), a
  helper the reader cannot model (a loop, an array, a bit-select
  assignment) stays free, an assertion it cannot parse (a `##` sequence) is
  left out, a helper with an asynchronous reset takes its reset value when
  a free "pulse" variable says the reset pulsed unseen between two edges
  (so a checker's `out_of_reset` guard is never read as `$past(rst_n)`),
  and anything past the node budget is "not proven" and stays to be
  judged. It must hold in every build the traces were made with - the
  testbench build with the values read from the bound checker's scope in
  its VCD, every other build with the checker's parameters, localparams
  and widths evaluated again from its declarations - and use at least one
  assertion (a rule true by its widths alone is no assertion's check).
  The assertions named are the smallest set the proof needed. The
  syntactic match is kept as a fallback, "same text", only where the proof
  could not read the candidate or an assertion; where it read them all and
  found the candidate not implied, the match is not trusted. Checked
  against the verdicts of earlier judged runs (their checkers at the
  judging commit): none of the candidates judged intended or coincidence
  is implied, and 139 of the 190 judged already checked (with a drafted
  property) are.
- **stimulus pace** (since; `stimulus_pace`, ids `P1`, ...): candidates
  that most likely say only how the stimulus is paced. A signal's
  drivers are the inputs that change at least `min_changes` times, whose
  changes leave at least half the counted clocks more than `max_delay`
  clocks away (an input that toggles faster would match every signal by
  chance), and within `max_delay` clocks after a change of which at least
  95% of the signal's own changes fall. A candidate is paced when the
  same rule holds on a driver: a pulse width or gap the driver itself
  never undercuts (or exceeds), a recurrence the driver's own changes
  give, an `eventually`, bounded response or not-before rule whose
  consequent only follows a driver (the wait is the stimulus's), a
  startup rule over clocks in which no input moved after any release.
  Each names its driver. Listed apart, in a collapsed section, not judged.
- **port wishlist** (`port_wishlist`): for every signal the checker has no
  port for, the candidates and anomalies it alone keeps from being a
  property as drafted (a `dut_` port for it would make them expressible),
  and those it blocks with other names. Adding a port is the designer's
  decision.
- **rare and unreached behaviour** (`rare`): a value held on at most 2
  counted clocks, a step of a small vector (not a state machine or a
  counter) seen once or twice, two values of two signals together on at
  most 2 clocks, two values together in only one kind of trace, and input
  combinations never reached - two 1-bit inputs at a combination, or an
  input at a value while a state register held a state it reached.
- **differential** (`differential`): the one- and two-signal templates
  mined again over the testbench traces alone and the shadow traces alone;
  a rule that holds on one kind and is in neither the mining over every
  trace nor the other kind's is (most likely) broken by the other kind - a
  testbench rule the shadow stimulus breaks is behaviour the testbench
  never reaches, and the other way round. A rule with a fixed number in it
  is left out when the kinds were built with different parameters.
  Since also: each such rule is tested directly on the other kind's
  traces (`implied.py` evaluates its drafted property clock by clock,
  under the reset as `disable iff`): "broken at" the first clock there
  that breaks it, "never exercised" when its antecedent never held there
  (a case that kind never reaches), and left out when it holds there too
  (the two minings only pruned it differently).

## Round 3 changes (since)

- Names from wildcard package imports: a checker with `import pmic_types_pkg::*`
  may name the package's enum constants and parameters (S_OFF); the gate and the
  differential read them from the package's own source.
- The gate appends to an existing TRACE-MINED CHECKERS section under a one-line
  note instead of a second banner, and every group cites its run folder beside
  the candidate id (ids restart in every run).
- A value is written as a parameter only when the signal is related to it (the
  two share a statement in the RTL or the checker); a value that merely equals
  an unrelated parameter in every build keeps its per-build form.
- Anomalies: a next-clock near-rule whose same-clock twin shows the same breaks
  is dropped, and a family of near-rules on one slowly changing configuration
  input bounding one count becomes one anomaly, with all its breaks and its
  members under `family`.
- A drafted property that the prover shows true with no assertion at all, in
  every build, is listed with the likely-checked ones as "true by
  construction" and gets no verdict.

## Round 3 changes, continued (since)

- **The prover knows the DUT's own reset.** `implied.py` reads the module's
  RTL reset branches (every `always_ff` with one `negedge` reset that opens
  with `if (!rst_n)`): a register reset there - or a port the module computes
  from such registers alone - holds its reset value, in each build's own
  parameter values, on every clock whose reset reads low at either edge or
  a pulse no edge sampled fell between them. So a rule true on the first
  edge after a reset release (both LEDs still at their reset value) or across
  an unsampled pulse (a count the reset lands at 0, the rule's own clear
  case) can be proved. A rule those reset values alone give, with no
  assertion, is not called checked (no assertion checks it) nor true by
  construction: it stays to be judged.
- **Bounds of the checker's models, by induction.** A model register of the
  checker (`model_qual_count`) gets an upper bound - one of the constants of
  its next-value expression - when its reset (asynchronous, or a low reset
  port in its next value) lands within it and its next value, every input
  free, stays within it. The bound holds on every clock after the first
  reset, so a proof may use it where it leaves the register free (the
  counter never passes `QUAL_CYCLES`). One-step induction only.
- **Implied but after an unsampled reset pulse.** Where a proof fails only
  because of the edge after a reset pulse no edge sampled - the checker's
  `out_of_reset` guard disarms its assertions there, a drafted
  `$past(rst_n)` guard does not see the pulse, and the reset may legally
  break the drafted rule (a hold the reset clears) - the candidate is
  proved again with no such pulse. Proved so, it is listed with the likely
  checked as "implied but after an unsampled reset pulse", never as a plain
  proof. Whether the module's traces had such a pulse is not used.
- **Restatements under the out-of-reset guard.** A restatement that moves a
  signal one clock or more back through a register the DUT resets
  asynchronously - a copy as `$past` of its source, an edge detect as
  `$rose`, a port that shows `next_state` one clock later, an RTL next value
  - is not the mined rule on the edge after an unsampled reset pulse. Such a
  draft takes the checker's out-of-reset guard (found by logic: a helper
  register its reset clears that reads true exactly where both edges read
  the reset high with no pulse between - `out_of_reset`, or a release count
  read as `!= 0`) at every clock a restated signal is read, from each side
  of the implication (a `|=>` consequent's as `!(guard) || (...)`). A
  checker with no such guard gets no such restatement: the candidate is not
  expressible, and `why_not` says so (`pwm_mask`'s `pulse_allowed`).
- **Definitions from the RTL.** A signal the checker cannot see whose inputs
  have too many values for a definition from the traces (`episode_start` is
  `running && fault_reg == 0 && cause`) is defined by its RTL expression - an
  `assign`, an `always_comb` (a `case` read as its chain of ifs), or an
  `always_ff` next value one clock back - with every hidden name inside it
  replaced by its own definition, every name mapped to the checker's, a
  parameter the checker lacks written as its value where every build has
  the same one, and a package's enum constant with its package. It is kept
  only when every counted clock (pair) of every trace confirms it. A signal
  a port already shows one clock later keeps that restatement instead: it
  reads the DUT's register, where the RTL's own expression would only
  restate the RTL (and come out true by construction).
- **A register the checker models itself.** A register of the module that
  the checker models with a helper of its own - the same asynchronous reset,
  the same reset value and the same next value over the checker's names
  (`pwm_sync_d` beside the checker's `pwm_sync_q`) - equals that helper on
  every clock after the first reset, across an unsampled pulse too, so the
  checker sees it under the helper's name. Where the checker has no
  out-of-reset guard, a copy or edge detect with a same-clock RTL definition
  over what the checker sees is written as that definition (`pwm_sync_q &
  ~pwm_sync` for `pwm_fall`) instead of through `$past`: exact across a
  reset pulse. A rule over such a register alone then reads the checker's
  own helper, and says little; judge it so.
- **A localparam that renames a parameter.** A localparam of the module
  that only renames (or width-casts) a parameter the checker is bound to -
  `pgood_gen`'s `TARGET`, `QUAL_CYCLES` in the checker - is written as that
  checker parameter where every build gives the two one value.
- **Every instance of the testbench.** A testbench that builds the module
  twice (`input_debounce`'s `u_dut_sym`, `RESET_VALUE` 0, beside
  `u_dut_asym`) gives a trace for each: the first as before, each other
  named `testbench_<instance>`, with its own scope and parameter values
  (and so its own build for the prover).
- **Impossible combinations left out.** A never-reached input combination
  that the RTL's own same-clock definitions make impossible in every build
  (a hard fault while `next_state`, computed from it, is not `S_OFF`) is no
  gap of the stimulus: it is left out of the rare list, and
  `rare_impossible` (and a line in `candidates.md`) says how many were. The
  quality report's input edges never seen in a state are not filtered: an
  edge's second clock is never fixed by a same-clock definition.

## Properties drafted

Each candidate carries its rule as a property body - what follows
`@(posedge clk) disable iff (!rst_n)` - and a cover, drafted mechanically
in the names the module's checker uses: the `.dut_x(x)` connections and
`.*` of its bind in `sva/bind_sva.sv`, and the parameter map of that bind.
A signal the checker has no port for but which is a registered copy of one
it has (`pwm_sync_d == $past(pwm_sync)`) is written as `$past` of that one,
with a `$past(rst_n)` guard, in every other rule over it; the candidate's
note says so. Any other candidate over a signal the checker has no port for
is listed as **not expressible**, with the names it lacks: it cannot become
a property as drafted without a new `dut_` port, and adding ports to a
checker is the designer's call, never this flow's (the judge may still
restate it over the ports the checker has).
The checker's ports are read from its header whatever their type - `logic`,
a packed width, `wire` or `var`, or a user-defined type such as
`state_t` (`supervisor`'s `state_out`) - and SystemVerilog's own words in a
drafted property (`inside`, a cast such as `int'(x)`) are never counted as
names the checker lacks.

Every drafted property is in what the checkers' simulator, Verilator 5,
accepts in a concurrent assertion: `|->`, `|=>`, `$past(x, n)` of an
expression, `$stable`, `$changed`, `$rose`, `$fell`, `$onehot`, `$onehot0`
and `inside`. It does not accept `##N` or `##[a:b]` delays, `[*N]`
repetition, `until` or `s_eventually`, so a wait over several clocks is a
`$past` chain, guarded by `$past(rst_n, k)` for each clock it reaches back,
and an unbounded `eventually` past 16 clocks is not drafted at all.

## Commands

From `verif_automation/`:

`python3 tools/trace_mining/mine.py --self-check` checks the readers that
take SystemVerilog and VCD text apart (the checker's ports, the names a
property uses, the sized numbers, the state registers, the pulses between
edges) against small fixed examples. Since: it also runs `implied.py`'s self-check -
the prover on small fixed implications and non-implications, an
asynchronously reset `out_of_reset` among them
(`python3 tools/trace_mining/implied.py --self-check` runs it alone, and
`implied.py --module m` proves every candidate of a mined module again and
prints each answer).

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

Since: for a module a cocotb suite tests, the slice is set the same way:

```
make mine MODULE=reg_file CAPTURE_OPTS="--cocotb-tests all --cocotb-rerun-events 0"
make mine MODULE=pmic_top CAPTURE_OPTS="--cocotb-checkers top"
make mine MODULE=supervisor CAPTURE_OPTS=--in-system
```

Output goes to `verif_automation/build/trace_mining/<module>/` (git-ignored):
`tb/` and `shadow/` (the builds and their VCDs, one per round), `traces.json`,
`quality.json` and `quality.md`, `candidates.json` and `candidates.md`.
`candidates.json` holds nothing of the wall clock - the capture's time stays
in `traces.json` and `quality.json`, the day mined in `candidates.md`'s
title - so a recapture of the same design gives it byte for byte.
Since also: `mine_cache.json` beside the traces keeps the proofs (`implied.py`) and the differential; it is used only while its key - a hash
of `traces.json`, the thresholds, every script of this folder, the
module's checker and `sva/bind_sva.sv` - is the same, so a rerun of the
same mining (`make mine_again`) reads them back and gives the same
`candidates.json` byte for byte. Mining the 14 modules with a checker
took about 480 s cold and 300 s with the cache (about 415 s before the
proofs were added).
Since: the key leaves out of `traces.json` what every recapture changes and
the mining never reads - the capture's wall-clock times and its commit - so
a recapture of the same design reuses the proofs too.
A
saturated capture of `pgood_gen` (5 traces, 120,000 clocks) takes about 40
seconds and its mining 2; `supervisor` (6 traces, 380,000 clocks) about
2 minutes and 15 seconds. `python3 tools/trace_mining/quality.py --module m`
measures the traces already captured again.

## What it does not do

- It never decides that a rule is intended: support is not intent.
- It sees only what the traces reached. A state the stimulus never entered
  gives no rule, and a rule that holds only because a state was never
  entered is listed like any other - that is the coincidence the judge
  looks for.
- It tests a fixed set of templates over one or two signals (a one-hot
  group and an input-change rule excepted); a rule over three signals at
  once - `a && b |=> c` - or over a window longer than `max_delay`, is not
  found, and neither is a relation through arithmetic (`x == y + z`), a
  `$past` relation more than one clock back, or a property that needs a
  model (a count of events since a point).
- It cannot tell a near-rule's legal break from a fault, and it lists a
  near-rule only when its breaks are few; a fault the stimulus hits often
  is not an anomaly, it is a failing rule - the testbench's job.
- Saturation is measured on its own feature set. A round that adds no
  feature is not proof the stimulus is complete: a case the features do not
  name (a sequence of three inputs, a value of a wide vector in between)
  can stay unreached. `quality.md` lists what it can see is missing, and the
  shadow profile is where to add it.
- It reads Verilator's VCD only, at the edges of one clock, one module at a
  time; cross-module rules are out of scope.
- Since: rules over three signals (`implies_and`, `next_and`), relations
  through arithmetic (`offset`, `sum`), relations under a condition
  (`cond_*`), copies up to four clocks back and startup rules are mined;
  still not found are rules over four or more signals at once, a `$past`
  relation that is not a plain copy more than one clock back, a sequence of
  three events, and a property that needs a model (a count of events since
  a point). A definition (above) is found only over at most four signals
  the checker sees, and stands for the signal only on the value
  combinations the traces reached.
- Since also: the "likely already checked" proof is bounded: it unrolls the
  checker's registers only as far back as the candidate reaches (and one
  clock more), so a rule that needs an invariant of a model (a count never
  past its target, proved by induction) is not proven; the assertions are
  taken in two rings around the candidate's signals, and a proof past the
  node budget is not proven - all of these keep the candidate for the
  judge. Stimulus pace is a lead, as the differential is: a rule it marks
  can still be a design rule the stimulus happens to pace. Near-rules over
  three events in order, or "b never before a since reset", are not mined.
