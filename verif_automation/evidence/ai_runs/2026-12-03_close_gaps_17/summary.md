# Gap closure for `strike_counter` - 2026-12-03 - commit 9973be0

Scratch run: `2026-12-03_192615_close_gaps`. Models: claude-opus-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | strike_counter.66.CST.1, strike_counter.66.SDL.1, strike_counter.165.CSK.1, strike_counter.167.CST.1, strike_counter.167.SDL.1 | unclosable | c_reset_with_pwm_high, c_reset_released_into_run |

- group 1: None of the five mutants can be seen from the checker's ports. Each one changes only the reset value of pwm_sync_d (66.CST, 66.SDL) or of clean_counter (165.CSK, 167.CST, 167.SDL). From the ports, a wrong value in either flop could only show as a strike clear that comes early or late, and that needs strike_level to be non-zero while a streak is running. Reset sets strike_level to zero (a_reset_clears). The only way to get a strike back is a hiccup entry, and a_contract_states_exclusive requires run_active to be low on that edge, so the streak is broken there and any leftover wrong value is cleared before a non-zero count could be forgiven. I added only two directed covers, under a new '// Gap closure: groups 1' section, plus testbench group 18. Group 18 asserts reset while pwm_sync is high in S_RUN and releases it with pwm_sync low and run_active still high. That is the situation a reset-value assertion would judge, and the covers show the testbench builds it. I wrote no assertion on the ports, because any port-only assertion would either be vacuous here or fire on a legal design (rule 16). The group can be closed once the two internal signals are bound in, as asked in out/pkg_request.md: a_reset_clears_clean_counter (!rst_n |-> dut_clean_counter == '0) and a_reset_clears_pwm_sync_d (!rst_n |-> !dut_pwm_sync_d), both with no disable iff. Testbench groups 12, 14 and 18 then drive what they need to kill all five mutants.

## Checker additions

```diff
--- a/sva/protect/strike_counter_sva.sv
+++ b/sva/protect/strike_counter_sva.sv
@@ -651,4 +651,36 @@
 */
 
+// Gap closure: groups 1 of the strike_counter gap decisions
+
+/*
+Purpose: Directed-scenario covers (gap group 1, reset values of the delay
+         flops and the clean-run counter). Cover-only group: no assertion.
+         The reset values of pwm_sync_d and clean_counter cannot be seen from
+         this checker's ports - reset zeroes strike_level, and the only way
+         to earn a strike again is a hiccup entry, which by
+         a_contract_states_exclusive happens with run_active low and so
+         breaks any streak a wrong reset value left behind. The reset-value
+         assertions need the two internal signals bound in as dut_ ports
+         (see pkg_request.md). These covers show the testbench builds the
+         situation those assertions would judge.
+
+         c_reset_with_pwm_high:       reset sampled with pwm_sync high in
+                                      S_RUN, so a delay flop that reset does
+                                      not clear would hold 1.
+         c_reset_released_into_run:   the first edge after a reset that held
+                                      pwm_sync high, in S_RUN with pwm_sync
+                                      low - where such a flop would see a
+                                      false falling edge.
+*/
+
+c_reset_with_pwm_high: cover property (@(posedge clk) !rst_n && run_active && pwm_sync);
+
+c_reset_released_into_run: cover property (@(posedge clk)
+    rst_n && run_active && !pwm_sync && $past(!rst_n && pwm_sync));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/strike_counter_tb.sv
+++ b/tb/protect/strike_counter_tb.sv
@@ -627,4 +627,33 @@
     repeat (2) @(posedge clk);
 
+    /*
+    Group 18: reset with pwm_sync high, released into S_RUN with it low.
+    ---
+    Two clean cycles in S_RUN, then pwm_sync raised and reset asserted with
+    a genuine falling edge while it is high, held for two clocks with
+    run_active high. Reset is released with pwm_sync low and run_active still
+    high, so a pwm_sync delay flop that reset does not clear would see a
+    false falling edge on the first edge out of reset, and a clean-run counter
+    that reset does not clear would carry its count on. Four clean cycles
+    follow. Gap group 1; lights c_reset_with_pwm_high and
+    c_reset_released_into_run. The faults are not visible on the ports with
+    strike_level zeroed by reset, so the reset-value assertions themselves
+    wait on the dut_ ports requested in pkg_request.md.
+    */
+
+    do_reset();
+    run_cycles(2);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    #1;
+    rst_n = 1'b0;
+    repeat (2) @(posedge clk);
+    #(DRIVE_OFFSET_NS);
+    pwm_sync = 1'b0;
+    rst_n    = 1'b1;
+    @(posedge clk);
+    repeat (CLEAN_TB - 1) drive_cycle();
+    set_state(1'b0, 1'b0);
+    @(posedge clk);
+
     finish_run("normal end");
 
```

## Request for a sva_pkg helper - nothing was changed, the designer decides

This needs a bind_sva.sv change, not a new sva_pkg helper. Bind two internal signals into strike_counter_sva the same way pwm_mask and pgood_gen do: .dut_clean_counter(clean_counter), .dut_pwm_sync_d(pwm_sync_d), plus .*. The full reasoning and the two reset-value assertions to add once the ports exist are in out/pkg_request.md.

Agent's note: The previous run wrote nothing the gate accepts. This run writes the checker with additions only and the testbench with one inserted group (group 18). Both add lines only; no existing line is changed. The new closure section has two covers and no assertions. I don't expect it to kill any of the five mutants, because the faults are not visible on this checker's ports. I've left the gate's header line in the format the task asks for ('groups 1'), even though it reads oddly with one group. My judgment, which the designer should check: these mutants are equivalent from the outside. Under every legal input, a wrong reset value in clean_counter or pwm_sync_d is cleared at the next hiccup entry, before it can change strike_level or latch_assert. The designer can either accept them as port-equivalent or approve the dut_ bind request in pkg_request.md, which closes the group with two simple reset-value assertions.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 8 turns, 143903 in / 8710 out, $0.494; attempt 2: 10 turns, 263870 in / 26291 out, $1.027

Testbench on the real RTL with the new checkers: survived, 22 SVA covers hit.
