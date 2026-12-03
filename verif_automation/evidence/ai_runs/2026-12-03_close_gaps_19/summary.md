# Gap closure for `strike_counter` - 2026-12-03 - commit 4c60483

Scratch run: `2026-12-03_201123_close_gaps`. Models: claude-opus-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | strike_counter.66.CST.1, strike_counter.66.SDL.1, strike_counter.165.CSK.1, strike_counter.167.CST.1, strike_counter.167.SDL.1 | checker_and_stimulus | a_reset_clears_internals, c_reset_clears_internals, c_reset_after_pwm_high |

- group 1: a_reset_clears_internals has no disable iff. On every clock where rst_n is low, it checks that dut_clean_counter is zero and dut_pwm_sync_d is low. The checker already has these two ports and the existing bind already connects them, so no bind or package change is needed. If the reset branch is never taken, or one of the two reset assignments is deleted or set to 1, at least one of these internals holds a non-zero value while reset is low. The mutants are: 66.CST/SDL on pwm_sync_d, 165.CSK on the reset branch, and 167.CST/SDL on clean_counter. Testbench group 18 drives the case that shows them: one strike, then two clean cycles in S_RUN so clean_counter is part-way through a streak. pwm_sync is then driven high and clocked into the delay flop, and reset is asserted with a real falling edge and held for two clocks. Without that, a two-state simulator reads 0 at time zero and hides the fault. c_reset_after_pwm_high shows that reset was asserted right after pwm_sync high was clocked in. For this fix, the only change from the refused run is the required closure comment line, added directly above PAC group 12.

## Checker additions

```diff
--- a/sva/protect/strike_counter_sva.sv
+++ b/sva/protect/strike_counter_sva.sv
@@ -655,4 +655,48 @@
 */
 
+// Gap closure: group 1 of the strike_counter gap decisions (2026-12-03)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 12 (gap group 1 of the
+         2026-12-03 decisions):
+         RESET CLEARS THE INTERNAL STATE. While rst_n is low the clean-run
+         streak count is zero and the one-clock copy of pwm_sync is low, so
+         the first clock after release neither sees a falling edge pwm_sync
+         never made nor resumes a streak from before the reset. A two-state
+         simulator holds 0 at time zero, so only a reset applied mid-run -
+         with the streak part-way and pwm_sync high - can show a flop that
+         reset fails to clear. Like group 1, no disable iff: reset is the
+         condition under test.
+
+         Two covers: any clock in reset (the antecedent), and the first clock
+         of a reset asserted after an edge that loaded pwm_sync high into the
+         copy - the case a reset value deleted from it shows in.
+*/
+
+property p_reset_clears_internals;
+
+  @(posedge clk)
+    !rst_n |-> (dut_clean_counter == '0) && !dut_pwm_sync_d;
+
+endproperty
+
+a_reset_clears_internals: assert property (p_reset_clears_internals)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_reset_clears_internals: in reset clean_counter = %0d, pwm_sync_d = %b",
+      dut_clean_counter, dut_pwm_sync_d));
+
+  end
+
+c_reset_clears_internals: cover property (@(posedge clk) !rst_n);
+
+c_reset_after_pwm_high: cover property (@(posedge clk)
+    !rst_n && $past(rst_n) && $past(pwm_sync));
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
@@ -627,4 +627,32 @@
     repeat (2) @(posedge clk);
 
+    /*
+    Group 18: reset asserted mid-streak with pwm_sync high.
+    ---
+    One strike and two clean cycles in S_RUN, so the clean-run counter is
+    part-way, then pwm_sync driven high and clocked in, so the pwm_sync
+    delay flop reads 1. Reset is asserted with a genuine falling edge just
+    after that edge and held two clocks with pwm_sync still high: both the
+    counter and the delay flop must read 0 throughout, which a reset value
+    deleted or set to 1 does not give. Released with pwm_sync low and S_RUN
+    left. Exercises a_reset_clears_internals and lights
+    c_reset_after_pwm_high.
+    */
+
+    do_reset();
+    hiccup();
+    run_cycles(2);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    @(posedge clk);
+    rst_n = 1'b1;
+    #1;
+    rst_n = 1'b0;
+    repeat (2) @(posedge clk);
+    #(DRIVE_OFFSET_NS);
+    pwm_sync   = 1'b0;
+    run_active = 1'b0;
+    rst_n      = 1'b1;
+    repeat (2) @(posedge clk);
+
     finish_run("normal end");
 
```

## Request for a sva_pkg helper - nothing was changed, the designer decides

""

Agent's note: The gate refused the earlier run because the reference checker already has a 'Gap closure' line from an earlier promoted run, for groups 1, 2 and 3. That line is not an addition, so the new block had no added closure comment of its own. This run adds '// Gap closure: group 1 of the strike_counter gap decisions (2026-12-03)' directly above the new PAC group 12. No existing checker line was changed. The testbench copy is unchanged from the refused run: group 18 is inserted before finish_run and changes no existing lines.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 10 turns, 245157 in / 25391 out, $0.928; attempt 2: 9 turns, 130890 in / 1962 out, $0.25

Testbench on the real RTL with the new checkers: survived, 22 SVA covers hit.

## Designer edits after the run

Before this run the designer bound two internals into the checker (bind_sva.sv: dut_clean_counter, dut_pwm_sync_d; two new checker ports), as the previous run asked in pkg_request.md. After promotion the designer offset one reset assertion in testbench group 18 by DRIVE_OFFSET_NS (lint T1); make mutate still kills all five.
