# Gap closure for `pwm_mask` - 2026-12-01 - commit d0e0831

Scratch run: `2026-12-01_170005_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pwm_mask.65.BDL.1, pwm_mask.65.CSK.1, pwm_mask.67.CST.1, pwm_mask.67.SDL.1, pwm_mask.68.CST.1, pwm_mask.68.SDL.1, pwm_mask.118.CSK.1, pwm_mask.120.SDL.1 | checker_and_stimulus | a_gc1_reset_values |
| 2 | pwm_mask.78.AOR.1, pwm_mask.78.CST.2, pwm_mask.78.STK.2, pwm_mask.78.VNG.1 | checker_and_stimulus | a_gc2_pulse_passes_to_ceiling, a_gc2_pulse_cut_after_ceiling |
| 3 | pwm_mask.76.AIM.4, pwm_mask.85.AIM.10 | checker_and_stimulus | a_gc3_lowered_ceiling_cuts |
| 4 | pwm_mask.84.AIM.1, pwm_mask.84.VNG.1 | checker_and_stimulus | a_gc4_stuck_high_stays_cut |

- group 1: Testbench applies reset mid-pulse and releases it with pwm_sync high. The checker looks at pwm_out and the first pulse after release. A missing reset of pwm_out, run_counter or pulse_allowed shows up as a wrong output. Unchanged from the previous attempt.

- group 2: Checks that a pulse shorter than the ceiling passes whole and one longer than it is cut at exactly max_on_counts+1 clocks. Unchanged from the previous attempt.

- group 3: Testbench lowers max_on_counts below the elapsed count mid-pulse. The checker requires the pulse to be cut. An equality compare, or a pulse_allowed that stays open, fails it. Unchanged from the previous attempt.

- group 4: Testbench holds pwm_sync high for more than the full counter range with a ceiling above half the range. The checker requires pwm_out to stay low after the cut, so a wrapping or inverted counter fails it. Unchanged from the previous attempt.

## The checker changes 1 existing place(s) - needs `APPROVE_EDITS=1` to promote


## Checker additions

```diff
--- a/sva/protect/pwm_mask_sva.sv
+++ b/sva/protect/pwm_mask_sva.sv
@@ -224,6 +224,240 @@
 
 
+// Gap closure: groups 1 to 4 of the pwm_mask gap decisions
+// Everything below is added; nothing above is changed.
+
+/*
+Gap closure helper logic. Rebuilt from the ports only, so the claims below do
+not lean on the DUT's own run_counter:
+  hi_run  - consecutive clock edges, up to this one, at which pwm_sync was
+            sampled high; cleared by reset and by a low pwm_sync. One bit wider
+            than the DUT counter so a stuck-high input is still counted after
+            the DUT counter would have wrapped.
+  m_prev  - max_on_counts as sampled at the previous edge.
+  m_const - high while max_on_counts has not changed since the first high
+            edge of the current pulse.
+*/
+
+logic [ON_TIME_W:0]   hi_run;
+logic [ON_TIME_W-1:0] m_prev;
+logic                 m_const;
+
+always_ff @(posedge clk) begin
+
+    /*
+    Purpose:
+    ---
+    Track hi_run, m_prev and m_const for the gap closure properties. Reset
+    values are given in the reset branch.
+    */
+
+    if (!rst_n) begin
+
+        hi_run  <= '0;
+        m_prev  <= '0;
+        m_const <= 1'b1;
+
+    end
+    else begin
+
+        m_prev <= max_on_counts;
+
+        if (!pwm_sync) begin
+
+            hi_run  <= '0;
+            m_const <= 1'b1;
+
+        end
+        else begin
+
+            if (!(&hi_run)) hi_run <= hi_run + 1'b1;
+            if ((hi_run != '0) && (max_on_counts != m_prev)) m_const <= 1'b0;
+
+        end
+
+    end
+
+end
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Gap closure group 1:
+         Reset values. Reset clears the run counter, and the mask is armed
+         again afterwards: a pulse that is still high when reset is released
+         comes out on the next edge, even if the pulse had been cut before
+         the reset. Needs a reset applied in the middle of a pulse.
+         The counter claim waits for the second clock in reset so it holds
+         whether the clear is asynchronous or clocked.
+*/
+
+property p_gc1_reset_clears_counter;
+
+  @(posedge clk)
+    (!rst_n && !$past(rst_n)) |-> (dut_run_counter == 0);
+
+endproperty
+
+a_gc1_reset_clears_counter: assert property (p_gc1_reset_clears_counter)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_gc1_reset_clears_counter: run_counter reads %0d after two clocks in reset, should be 0",
+      dut_run_counter));
+
+  end
+
+c_gc1_reset_clears_counter: cover property (@(posedge clk) (!rst_n && !$past(rst_n)));
+
+c_gc1_reset_mid_pulse: cover property (@(posedge clk) (!rst_n && $past(rst_n) && pwm_sync));
+
+property p_gc1_reset_rearms_pulse;
+
+  @(posedge clk) disable iff (!rst_n)
+    (rst_n && !$past(rst_n) && pwm_sync) |=> pwm_out;
+
+endproperty
+
+a_gc1_reset_rearms_pulse: assert property (p_gc1_reset_rearms_pulse)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_gc1_reset_rearms_pulse: pulse high at reset release did not reach pwm_out"));
+
+  end
+
+c_gc1_reset_rearms_pulse: cover property (@(posedge clk) disable iff (!rst_n)
+   (rst_n && !$past(rst_n) && pwm_sync));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Gap closure group 2:
+         Truncation point pinned from both sides, from the ports only. With
+         max_on_counts steady through the pulse, a pulse is passed whole for
+         its first max_on_counts+1 clocks (pwm_out is high on the edge after
+         each such pwm_sync clock) and is gone on the edge after the clock
+         that is number max_on_counts+2. The upper bound alone (group 6) lets
+         an early cut through; the pass claim below stops it.
+*/
+
+property p_gc2_pulse_passes_to_ceiling;
+
+  @(posedge clk) disable iff (!rst_n)
+    (m_const && (hi_run != '0) && (int'(hi_run) <= (int'(m_prev) + 1))) |-> pwm_out;
+
+endproperty
+
+a_gc2_pulse_passes_to_ceiling: assert property (p_gc2_pulse_passes_to_ceiling)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_gc2_pulse_passes_to_ceiling: pulse cut early, pwm_sync high %0d clocks, ceiling %0d",
+      hi_run, m_prev));
+
+  end
+
+c_gc2_pulse_passes_to_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
+   (m_const && (hi_run != '0) && (int'(hi_run) <= (int'(m_prev) + 1))));
+
+c_gc2_last_passed_clock: cover property (@(posedge clk) disable iff (!rst_n)
+   (m_const && (int'(hi_run) == (int'(m_prev) + 1))));
+
+property p_gc2_pulse_cut_after_ceiling;
+
+  @(posedge clk) disable iff (!rst_n)
+    (m_const && (int'(hi_run) == (int'(m_prev) + 2))) |-> !pwm_out;
+
+endproperty
+
+a_gc2_pulse_cut_after_ceiling: assert property (p_gc2_pulse_cut_after_ceiling)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_gc2_pulse_cut_after_ceiling: pulse still high, pwm_sync high %0d clocks, ceiling %0d",
+      hi_run, m_prev));
+
+  end
+
+c_gc2_pulse_cut_after_ceiling: cover property (@(posedge clk) disable iff (!rst_n)
+   (m_const && (int'(hi_run) == (int'(m_prev) + 2))));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Gap closure group 3:
+         Ceiling lowered below the elapsed count in the middle of a pulse
+         (a MAX_ON write during soft start). On the edge where max_on_counts
+         is seen below its previous value and at or below the number of
+         pwm_sync clocks already counted, the pulse must be gone two edges
+         later.
+*/
+
+property p_gc3_lowered_ceiling_cuts;
+
+  @(posedge clk) disable iff (!rst_n)
+    (pwm_sync && (hi_run != '0) && (max_on_counts < m_prev)
+      && (int'(hi_run) >= int'(max_on_counts))) |-> ##2 !pwm_out;
+
+endproperty
+
+a_gc3_lowered_ceiling_cuts: assert property (p_gc3_lowered_ceiling_cuts)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_gc3_lowered_ceiling_cuts: pulse not cut after the ceiling was lowered to %0d, pwm_sync high %0d clocks",
+      $past(max_on_counts, 2), $past(hi_run, 2)));
+
+  end
+
+c_gc3_lowered_ceiling_cuts: cover property (@(posedge clk) disable iff (!rst_n)
+   (pwm_sync && (hi_run != '0) && (max_on_counts < m_prev)
+     && (int'(hi_run) >= int'(max_on_counts))));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Gap closure group 4:
+         pwm_sync held high far past the truncation point, longer than the
+         DUT counter range, with a ceiling above half the range. Once the
+         pulse is cut it stays cut for as long as pwm_sync stays high: a
+         counter that wraps or flips back below the ceiling must not give a
+         second turn-on.
+*/
+
+property p_gc4_stuck_high_stays_cut;
+
+  @(posedge clk) disable iff (!rst_n)
+    (m_const && (int'(hi_run) >= (int'(m_prev) + 2))) |-> !pwm_out;
+
+endproperty
+
+a_gc4_stuck_high_stays_cut: assert property (p_gc4_stuck_high_stays_cut)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_gc4_stuck_high_stays_cut: pwm_out high again after the cut, pwm_sync high %0d clocks, ceiling %0d",
+      hi_run, m_prev));
+
+  end
+
+c_gc4_stuck_high_stays_cut: cover property (@(posedge clk) disable iff (!rst_n)
+   (m_const && hi_run[ON_TIME_W] && max_on_counts[ON_TIME_W-1]
+     && (int'(hi_run) >= (int'(m_prev) + 2))));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
 
 `default_nettype wire
-
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/pwm_mask_tb.sv
+++ b/tb/protect/pwm_mask_tb.sv
@@ -67,4 +67,8 @@
 //          boundary cases are a handful of clocks.
 localparam int CEILING = 6;
+// HIGH_CEILING: a ceiling above half the counter range, used by the
+//               stuck-high group so a counter that flips or wraps lands
+//               back below it.
+localparam int HIGH_CEILING = 3 * (1 << (ON_TIME_W - 2));
 logic [ON_TIME_W-1:0] max_on_counts = ON_TIME_W'(CEILING);
 logic pwm_sync = 1'b0;
@@ -215,4 +219,75 @@
 
 
+task automatic drive_pulse_reset_mid(input int high_clks, input int reset_clks,
+                                     input int high_after, input int low_clks);
+
+    /*
+    Purpose:
+    ---
+    drive_pulse_reset_mid: raises pwm_sync, applies reset after high_clks
+    clocks with the pulse still high, holds it reset_clks clocks and releases
+    it with pwm_sync still high, then keeps the pulse up for high_after more
+    clocks before the low phase. rst_n is high on entry, so the fall is a
+    genuine negedge.
+    */
+
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    repeat (high_clks) @(posedge clk);
+    #(DRIVE_OFFSET_NS) rst_n = 1'b0;
+    repeat (reset_clks) @(posedge clk);
+    #(DRIVE_OFFSET_NS) rst_n = 1'b1;
+    repeat (high_after) @(posedge clk);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b0;
+    repeat (low_clks) @(posedge clk);
+
+endtask
+
+
+task automatic drive_pulse_lower_ceiling(input logic [ON_TIME_W-1:0] start_ceiling, input int high_clks,
+                                         input logic [ON_TIME_W-1:0] new_ceiling, input int high_after,
+                                         input int low_clks);
+
+    /*
+    Purpose:
+    ---
+    drive_pulse_lower_ceiling: one pulse started under start_ceiling. After
+    high_clks clocks, with the count still below start_ceiling, the ceiling is
+    lowered to new_ceiling - below the count already elapsed - and the pulse
+    is held high for high_after more clocks. The ceiling goes back to CEILING
+    with the low phase.
+    */
+
+    #(DRIVE_OFFSET_NS) max_on_counts = start_ceiling;
+    pwm_sync = 1'b1;
+    repeat (high_clks) @(posedge clk);
+    #(DRIVE_OFFSET_NS) max_on_counts = new_ceiling;
+    repeat (high_after) @(posedge clk);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b0;
+    max_on_counts = ON_TIME_W'(CEILING);
+    repeat (low_clks) @(posedge clk);
+
+endtask
+
+
+task automatic drive_pulse_stuck_high(input logic [ON_TIME_W-1:0] ceiling, input int high_clks, input int low_clks);
+
+    /*
+    Purpose:
+    ---
+    drive_pulse_stuck_high: one pulse held high for high_clks clocks under the
+    given ceiling, long enough to outlast the counter range. The ceiling goes
+    back to CEILING with the low phase.
+    */
+
+    #(DRIVE_OFFSET_NS) max_on_counts = ceiling;
+    pwm_sync = 1'b1;
+    repeat (high_clks) @(posedge clk);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b0;
+    max_on_counts = ON_TIME_W'(CEILING);
+    repeat (low_clks) @(posedge clk);
+
+endtask
+
+
 initial begin
 
@@ -317,4 +392,45 @@
     drive_pulse (3*CEILING, 4);
 
+    /*
+     Group 7: reset in the middle of a pulse, released with pwm_sync high.
+     ---
+     Closes gap group 1. First the reset lands at three clocks into a pulse,
+     with pwm_out high and run_counter part way up; then at CEILING+4 clocks,
+     after the pulse has been cut and pulse_allowed cleared. Both times reset
+     is released with pwm_sync still high, so the run counter must be back at
+     zero, pwm_out low during reset, and the pulse must be re-armed and come
+     out on the next edge. Exercises a_gc1_reset_clears_counter,
+     a_gc1_reset_rearms_pulse and a_pwm_out_low_on_reset.
+     */
+
+    drive_pulse_reset_mid(3, RESET_CLKS, 3, 4);
+    drive_pulse_reset_mid(CEILING + 4, RESET_CLKS, CEILING + 4, 4);
+
+    /*
+     Group 8: ceiling lowered below the elapsed count mid-pulse.
+     ---
+     Closes gap group 3. The pulse starts under a ceiling of CEILING+4; after
+     CEILING clocks the ceiling is written down to 2, below the count already
+     elapsed, as a MAX_ON write during soft start would do. The pulse must be
+     cut two edges later. Exercises a_gc3_lowered_ceiling_cuts and
+     a_long_pulses_truncated.
+     */
+
+    drive_pulse_lower_ceiling(ON_TIME_W'(CEILING + 4), CEILING, ON_TIME_W'(2), CEILING, 4);
+
+    /*
+     Group 9: input stuck high past the counter range, ceiling above half range.
+     ---
+     Closes gap groups 2 and 4. The ceiling is HIGH_CEILING, above half the
+     counter range, and pwm_sync stays high for one full counter range plus
+     eight clocks. The pulse must be cut at HIGH_CEILING+1 clocks and stay cut:
+     a counter that wraps, or that flips to its complement, would land back
+     below the ceiling and give a second turn-on. Exercises
+     a_gc4_stuck_high_stays_cut, a_gc2_pulse_passes_to_ceiling and
+     a_gc2_pulse_cut_after_ceiling.
+     */
+
+    drive_pulse_stuck_high(ON_TIME_W'(HIGH_CEILING),(1 << ON_TIME_W) + 8, 4);
+
 
     finish_run("normal end");
```

Agent's note: I only fixed the UNUSEDSIGNAL refusal, and I haven't rebuilt or re-run the gate. In out/tb_additions/pwm_mask_tb.sv, the ceiling arguments of drive_pulse_lower_ceiling (start_ceiling, new_ceiling) and drive_pulse_stuck_high (ceiling) were `int`, and only their low ON_TIME_W bits were read. They are now `logic [ON_TIME_W-1:0]`. The ON_TIME_W' casts inside the tasks are gone. The call sites cast their constants to ON_TIME_W' instead. No existing testbench lines changed, and the checker file is untouched.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 9 turns, 167567 in / 37764 out, $0.633; attempt 2: 10 turns, 137874 in / 4041 out, $0.123; attempt 3: 12 turns, 65821 in / 3131 out, $0.09

Testbench on the real RTL with the new checkers: survived, 14 SVA covers hit.
