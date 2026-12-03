# Gap closure for `input_debounce` - 2026-12-03 - commit e2d263a

Scratch run: `2026-12-03_171012_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | input_debounce.124.CSK.1, input_debounce.126.SDL.1, input_debounce.126.CST.1 | checker_and_stimulus | a_gap1_counter_clear_in_reset, c_gap1_counter_clear_in_reset, a_gap2_flag_out_qualified_strict |
| 2 | input_debounce.139.CST.1 | checker_written | a_gap2_flag_out_qualified_strict, c_gap2_flag_out_qualified_strict |

- group 1: New assertion requires dut_disagree_counter==0 whenever rst_n is low, which kills a counter that is not cleared or is reset to 1. New TB group 5 resets mid-window on the sym DUT (flag_in high, 3 clocks in) and on the asym DUT (flag_in low, 2 clocks in), so a stale counter shortens the first post-reset window. The strict lower bound (hold_count >= flip_target) then fails on the early flip.

- group 2: The existing a_flag_out_qualified uses hold_count+1 >= target, which accepts a flip one clock early. The new strict property demands hold_count >= flip_target at the edge a flip is seen, because hold_count already includes the flip edge. That pins the lower bound exactly. The existing group-4 stimulus (flag_in reversing right after a flip) already drives the case, so an early qualification after a reversal fails it. It is added as a new property and no existing line changes.

## Checker additions

```diff
--- a/sva/inputs/input_debounce_sva.sv
+++ b/sva/inputs/input_debounce_sva.sv
@@ -325,4 +325,80 @@
 */
 
+// Gap closure: groups 1, 2 of the input_debounce gap decisions
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Gap group 1:
+         The DUT's disagree_counter is zero whenever reset is asserted. A
+         counter that is not cleared by reset, or is cleared to a non-zero
+         value, keeps a stale partial window across a mid-window reset, so
+         the first window after release qualifies early. The reset is read
+         on the clock edge, after the asynchronous clear has landed. The
+         early qualification itself is caught by gap group 2's strict lower
+         bound once the testbench resets in the middle of a window.
+*/
+
+property p_gap1_counter_clear_in_reset;
+
+  @(posedge clk)
+    (!rst_n) |-> (dut_disagree_counter == '0);
+
+endproperty
+
+a_gap1_counter_clear_in_reset: assert property (p_gap1_counter_clear_in_reset)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_gap1_counter_clear_in_reset: disagree_counter=%0d while rst_n is low",
+       dut_disagree_counter));
+
+  end
+
+c_gap1_counter_clear_in_reset: cover property (@(posedge clk) !rst_n);
+
+/*
+//////////////////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Gap group 2 (also closes the timing
+         half of gap group 1):
+         STRICT LOWER BOUND. A flip seen on this edge happened on the edge
+         before, when hold_count already held every disagreeing edge up to
+         and including that one. So the count read now, without the +1 that
+         a_flag_out_qualified adds, must already reach the target of the
+         level flag_out took. The +1 makes group 3 one clock loose: a flip
+         one clock early still satisfies it. The strict form also covers
+         the window that starts on the clock after a flip, where flag_in has
+         reversed at once and the restart value of the DUT's counter is
+         decisive, and the first window after a reset, where a stale or
+         wrongly preset counter shortens it. Group 4 gives the other bound
+         at the same edge, so together the flip is pinned to one clock.
+*/
+
+property p_gap2_flag_out_qualified_strict;
+
+  @(posedge clk) disable iff (!rst_n)
+    (clks_since_release && $changed(flag_out))
+      |-> (hold_count >= flip_target);
+
+endproperty
+
+a_gap2_flag_out_qualified_strict: assert property (p_gap2_flag_out_qualified_strict)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_gap2_flag_out_qualified_strict: flag_out changed to %b with hold_count=%0d, target=%0d",
+       flag_out, hold_count, flip_target));
+
+  end
+
+c_gap2_flag_out_qualified_strict: cover property (@(posedge clk) disable iff (!rst_n)
+                                      clks_since_release && $changed(flag_out)
+                                      && (hold_count >= flip_target));
+
+/*
+//////////////////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/inputs/input_debounce_tb.sv
+++ b/tb/inputs/input_debounce_tb.sv
@@ -340,4 +340,31 @@
 
 
+    /*
+    Group 5: reset in the middle of a window.
+    ---
+    The first reset happens at time zero, where every counter already holds
+    zero, so a counter that is not cleared by reset, or is cleared to a wrong
+    value, cannot be seen. Here reset lands mid-window, on the symmetric DUT
+    first and on the asymmetric DUT second, and flag_in is held through the
+    release so the window that follows reset is the one that would be
+    shortened by a stale count. do_reset releases reset for RESET_CLKS clocks
+    and the hold afterwards is long enough for both DUTs to finish the window.
+    The two DUTs reset to opposite levels, so only the one whose reset level
+    disagrees with flag_in has a window to shorten: flag_in high for the
+    symmetric one, flag_in low for the asymmetric one.
+    flag_out was already at the level it earned in group 4, so flag_in is
+    driven to the opposite level of the DUT under test before the reset.
+    */
+
+    #(DRIVE_OFFSET_NS) flag_in = 1'b1;
+    repeat (3) @(posedge clk);          // symmetric DUT three clocks into its assert window
+    do_reset();
+    repeat (12) @(posedge clk);
+    #(DRIVE_OFFSET_NS) flag_in = 1'b0;
+    repeat (2) @(posedge clk);          // asymmetric DUT two clocks into its release window
+    do_reset();
+    repeat (12) @(posedge clk);
+
+
     finish_run("normal end");
 
```

Agent's note: Nothing was compiled or simulated, so the gate must confirm the strict bound passes on the real RTL. I derived it from the existing upper-bound property: the flip lands at edge N and is seen at edge N+1 with hold_count==N. The old a_flag_out_qualified is now redundant but kept. Mutant 124.CSK.1 (if (1'b0)) depends on what that line does in the RTL, which I cannot see. If it survives, the designer should check it. No RTL change request is raised. The testbench edit is insertion only: group 5 goes in before finish_run and adds roughly 60 clocks, well inside the 10 us watchdog.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 11 turns, 193153 in / 23824 out, $0.429

Testbench on the real RTL with the new checkers: survived, 8 SVA covers hit.
