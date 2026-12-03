# Request: two `dut_` ports on the strike_counter bind (gap group 1)

No new helper is needed in `sva_pkg.sv`. Gap group 1 needs two internal signals
bound into `strike_counter_sva`, the same way `pwm_mask`, `pgood_gen` and `fault_LED`
already bind their internal counters.

## Proposed bind_sva.sv change

```systemverilog
bind strike_counter strike_counter_sva #(
    .CLEAN_RUN_W(CLEAN_RUN_W),
    .STRIKE_W(STRIKE_W)
) u_sva (
    .dut_clean_counter(clean_counter),
    .dut_pwm_sync_d   (pwm_sync_d),
    .*
);
```

The names come from the mutant descriptions (`clean_counter`, `pwm_sync_d`).

## Why the port-only checker cannot close the group

All five mutants change only the reset value of `pwm_sync_d` (66.CST, 66.SDL)
or of `clean_counter` (165.CSK, 167.CST, 167.SDL). From the ports, the only
place either signal shows is a strike clear that comes early or late, and that
needs `strike_level != 0` while a streak runs. That never happens after a reset:

- reset clears `strike_level` to 0 (a_reset_clears), so a clear that comes too
  early or too late in the streak that starts at reset changes nothing.
- a strike after reset needs `hiccup_active`, which cannot be high together
  with `run_active` (a_contract_states_exclusive). On the entry edge,
  `run_active` is low, and leaving S_RUN restarts the streak. Groups 8 and 9
  of the testbench, with a_clear_earned, show that the DUT does this. So any
  wrong value left in `clean_counter` or `pwm_sync_d` by reset is cleared
  before a non-zero count could be forgiven.

So, under every legal input, the ports behave the same with or without these
mutants. Testbench groups 12, 14 and 17 already apply a reset in the middle of
a run, and the mutants still survive them. More stimulus will not help.

## Checks that would close it once the ports are bound (in the house PAC style)

- `a_reset_clears_clean_counter`: `@(posedge clk) !rst_n |-> dut_clean_counter == '0`
  (no disable iff, like a_reset_clears). This kills 165.CSK, 167.CST and
  167.SDL in testbench group 12, where reset is applied after three clean
  cycles in S_RUN, and in group 14. Cover: `!rst_n && $past(clean_cycles) != '0`.
- `a_reset_clears_pwm_sync_d`: `@(posedge clk) !rst_n |-> !dut_pwm_sync_d`.
  This kills 66.CST at any reset that has a clock edge in it. 66.SDL also needs
  a reset asserted while `pwm_sync` is high, so that the flop holds 1. That is
  one inserted testbench group: `pwm_sync = 1`, then a falling edge on `rst_n`
  for two clocks, then release with `pwm_sync` low. Cover:
  `!rst_n && pwm_sync_q`. (`pwm_sync_q` is reset by the checker, so the cover
  should instead use `$past(pwm_sync)` sampled before the reset.)

Both checks are reset-value claims on internal state: what reset must do,
written from the module's own documentation. They do not copy any RTL
expression.
