# Request: cp_sync and BLANK_CLKS on fault_arbiter_sva

Clauses C1 (which comparator reading each sample takes) and C6 (the
BLANK_CLKS lookback) can only be checked against the comparator itself.

- Port: `input wire logic cp_sync` on `fault_arbiter_sva`. It is a port of
  fault_arbiter, so the existing `.*` in the bind would connect it; no
  `dut_` internal is needed.
- Parameter: `BLANK_CLKS` on `fault_arbiter_sva`, passed in the bind beside
  WINDOW_RUN and WINDOW_SS (`.BLANK_CLKS(BLANK_CLKS)`).

With both, a checker-owned BLANK_CLKS-deep history of cp_sync gives the bit
each sample must take, and the windows of groups 9 and 10 could be built from that
bit instead of from the count's step - checking the count's exact value, not
only that it is the count of some window of the right length.

Why nothing existing will do: the checker header keeps cp_sync off the
checker on purpose and leaves the exact count to the testbench's reference
model, which already checks it. This request is only for the designer to
weigh against that choice; nothing was changed.
