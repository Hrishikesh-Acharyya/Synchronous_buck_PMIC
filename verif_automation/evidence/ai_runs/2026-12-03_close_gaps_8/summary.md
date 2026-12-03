# Gap closure for `pgood_gen` - 2026-12-03 - commit e2d263a

Scratch run: `2026-12-03_172018_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pgood_gen.72.STK.2, pgood_gen.72.VNG.1, pgood_gen.89.AIM.1, pgood_gen.89.CTD.2, pgood_gen.89.CTN.1, pgood_gen.89.LCR.1, pgood_gen.89.UOD.1, pgood_gen.89.VNG.1, pgood_gen.132.CSK.2, pgood_gen.140.AOR.1 | checker_and_stimulus | a_qualify_counter_matches_pwm_sync_falls, c_qualify_counter_midcount, a_pgood_low_until_timed_qualified, c_timed_count_short_rail_good |
| 2 | pgood_gen.124.AIM.7 | checker_and_stimulus | a_dip_on_cycle_boundary_restarts, c_dip_on_cycle_boundary, a_qualify_counter_matches_pwm_sync_falls |
| 3 | pgood_gen.64.CSK.1, pgood_gen.66.CST.1, pgood_gen.66.SDL.1, pgood_gen.114.CSK.1, pgood_gen.116.CST.1, pgood_gen.116.SDL.1 | checker_and_stimulus | a_qualify_counter_matches_pwm_sync_falls, c_first_edge_after_reset_good |

- group 1: The checker keeps its own previous-pwm_sync register and a reference qualifying count. It advances on pwm_sync falling edges seen at the ports and clears on a bad rail, a departure from S_RUN or reset. a_qualify_counter_matches_pwm_sync_falls requires dut_qualify_counter to equal this count on every edge out of reset. That catches a faulty edge detector at once: pwm_sync_d stuck or inverted, a pulse on both edges, a dropped or negated term, & changed to |, a counter that never advances, or a decrement. a_pgood_low_until_timed_qualified requires PGOOD low until the count of pwm_sync falls reaches QUAL_CYCLES, which times the rise from outside the module. The existing stimulus already drives the good run from zero, so no new stimulus is needed for this group.

- group 2: a_dip_on_cycle_boundary_restarts requires the counter to be 0 on the next edge when pwm_sync falls on the same clock as !pgood_comp or !run_active. The model count is also cleared with priority over the boundary, so the equality check fires too. The testbench never drove this, so I added task drive_cycle_dip and Group 11. Both signals are dropped on the falling-edge clock, once for pgood_comp and once for run_active. The count is run up first, so an advance instead of a restart makes the count differ, and the rise is later timed over QUAL_CYCLES_TB cycles.

- group 3: The equality check is enabled again on the first edge after reset release, where the reference count is 0. A counter reset value of 1, a counter that is not cleared, or a reset that never happens shows as a count mismatch. A wrong pwm_sync_d reset (never reset, deleted, or reset to 1) shows as a spurious cycle boundary on the first clock after release. I added task do_reset_pwm_high and Group 10. The counter is run to QUAL_CYCLES_TB-2 with pwm_sync high for two clocks. Reset is applied there and released with pwm_sync low and both live conditions high. c_first_edge_after_reset_good confirms the scenario was reached.

## Checker additions

```diff
--- a/sva/status/pgood_gen_sva.sv
+++ b/sva/status/pgood_gen_sva.sv
@@ -43,4 +43,5 @@
     input  wire logic                     run_active,
     input  wire logic                     PGOOD,
+    input  wire logic                     pwm_sync,
     // DUT internals, connected explicitly in bind_sva.sv
     input  wire logic [PGOOD_DELAY_W-1:0] dut_qualify_counter,
@@ -256,4 +257,150 @@
 
 
+// Gap closure: groups 1, 2, 3 of the pgood_gen gap decisions
+
+logic [PGOOD_DELAY_W-1:0] model_qual_count;
+logic                     model_pwm_prev;
+logic                     model_pwm_fall;
+
+assign model_pwm_fall = model_pwm_prev && !pwm_sync;
+
+always_ff @(posedge clk) begin
+
+    /*
+    Purpose:
+    ---
+    Checker-local reference for the qualifying count, rebuilt from the module's
+    ports and its documented behaviour. The previous pwm_sync is remembered
+    here, not read from the DUT, so a fault in the DUT's own edge detector or
+    its reset values shows up as a difference. Reset clears everything; a bad
+    rail or a departure from S_RUN restarts the count and wins over a cycle
+    boundary on the same clock; otherwise the count advances once per falling
+    edge of pwm_sync and holds at QUAL_CYCLES.
+    */
+
+    if (!rst_n) begin
+
+        model_pwm_prev   <= 1'b0;
+        model_qual_count <= '0;
+
+    end
+    else begin
+
+        model_pwm_prev <= pwm_sync;
+
+        if (!pgood_comp || !run_active) begin
+
+            model_qual_count <= '0;
+
+        end
+        else if (model_pwm_fall && (model_qual_count != QUAL_CYCLES)) begin
+
+            model_qual_count <= model_qual_count + PGOOD_DELAY_W'(1);
+
+        end
+
+    end
+
+end
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 7 (closes gap groups 1 and 3):
+         The DUT's qualifying counter equals the count of pwm_sync falling
+         edges seen from outside since the start of the current good run, on
+         every edge out of reset. The first edge after reset release is
+         included, so a reset value that is wrong - in the counter or in the
+         stored previous pwm_sync, which shows as a spurious cycle boundary on
+         the first clock - is seen there. Qualification time is therefore
+         timed in pwm_sync falling edges, not in the module's own pulse.
+*/
+
+property p_qualify_counter_matches_pwm_sync_falls;
+
+  @(posedge clk) disable iff (!rst_n)
+    dut_qualify_counter == model_qual_count;
+
+endproperty
+
+a_qualify_counter_matches_pwm_sync_falls: assert property (p_qualify_counter_matches_pwm_sync_falls)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_qualify_counter_matches_pwm_sync_falls: counter reads %0d, pwm_sync falling edges give %0d",
+     dut_qualify_counter, model_qual_count));
+
+  end
+
+c_qualify_counter_midcount: cover property (@(posedge clk) disable iff (!rst_n)
+  (model_qual_count != 0) && (model_qual_count != QUAL_CYCLES));
+
+c_first_edge_after_reset_good: cover property (@(posedge clk) disable iff (!rst_n)
+  !$past(rst_n) && pgood_comp && run_active && !pwm_sync);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 8 (closes gap group 1):
+         PGOOD stays low until the externally timed count has reached
+         QUAL_CYCLES falling edges of pwm_sync. A rise one cycle early, or on
+         the wrong edge of pwm_sync, is seen on the edge where it happens.
+*/
+
+property p_pgood_low_until_timed_qualified;
+
+  @(posedge clk) disable iff (!rst_n)
+    (model_qual_count != QUAL_CYCLES) |-> !PGOOD;
+
+endproperty
+
+a_pgood_low_until_timed_qualified: assert property (p_pgood_low_until_timed_qualified)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_pgood_low_until_timed_qualified: PGOOD high with only %0d pwm_sync falling edges counted",
+     model_qual_count));
+
+  end
+
+c_timed_count_short_rail_good: cover property (@(posedge clk) disable iff (!rst_n)
+  (model_qual_count != QUAL_CYCLES) && pgood_comp && run_active);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 9 (closes gap group 2):
+         A cycle boundary on the same clock as a comparator dip or a departure
+         from S_RUN restarts the count; it does not advance it. The count is
+         zero on the next edge whatever the boundary did.
+*/
+
+property p_dip_on_cycle_boundary_restarts;
+
+  @(posedge clk) disable iff (!rst_n)
+    ($past(rst_n) && model_pwm_fall && (!pgood_comp || !run_active))
+    |=> (dut_qualify_counter == 0);
+
+endproperty
+
+a_dip_on_cycle_boundary_restarts: assert property (p_dip_on_cycle_boundary_restarts)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_dip_on_cycle_boundary_restarts: counter reads %0d after a dip on a pwm_sync falling edge",
+     dut_qualify_counter));
+
+  end
+
+c_dip_on_cycle_boundary: cover property (@(posedge clk) disable iff (!rst_n)
+  $past(rst_n) && model_pwm_fall && (!pgood_comp || !run_active));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/status/pgood_gen_tb.sv
+++ b/tb/status/pgood_gen_tb.sv
@@ -243,4 +243,48 @@
 
 
+task automatic drive_cycle_dip(input logic drop_comp, input logic drop_run);
+
+    /*
+    Purpose:
+    ---
+    drive_cycle_dip: one pwm_sync switching cycle whose falling edge lands on
+    the same clock as a drop of pgood_comp, of run_active, or of both. The
+    caller restores the dropped signal afterwards. Used to see that a dip on
+    the cycle boundary restarts the qualifying count rather than advancing it.
+    */
+
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    repeat (3) @(posedge clk);
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b0;
+    if (drop_comp) pgood_comp = 1'b0;
+    if (drop_run)  run_active = 1'b0;
+    repeat (3) @(posedge clk);
+
+endtask
+
+
+task automatic do_reset_pwm_high();
+
+    /*
+    Purpose:
+    ---
+    do_reset_pwm_high: a reset applied while pwm_sync is high, released with
+    pwm_sync already low and both live conditions high. The first clock after
+    release then sees pwm_sync low: a stored previous pwm_sync that reset did
+    not clear reads as a cycle boundary there. The last statement consumes that
+    first edge so the next drive_cycle() starts after it.
+    */
+
+    rst_n = 1'b1;
+    #1;
+    rst_n = 1'b0;
+    repeat (RESET_CLKS) @(posedge clk);
+    #(DRIVE_OFFSET_NS) rst_n = 1'b1;
+    #1 pwm_sync = 1'b0;
+    @(posedge clk);
+
+endtask
+
+
 initial begin
 
@@ -385,4 +429,56 @@
     repeat (QUAL_CYCLES_TB + 1) drive_cycle();
 
+    /*
+    Group 10: reset mid-qualification, with pwm_sync high.
+    ---
+    The counter is cleared by a one-clock dip, then run to QUAL_CYCLES_TB-2
+    with both live conditions high, and pwm_sync is left high for two clocks
+    so the stored previous pwm_sync is high. Reset is applied there and
+    released with pwm_sync low and the rail still good. Reset must clear the
+    counter and the stored pwm_sync: otherwise the count survives, or the
+    first clock after release reads a cycle boundary that never happened.
+    The full count is then run to time the rise from the restart.
+    */
+
+    #(DRIVE_OFFSET_NS) pgood_comp = 1'b0;
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS) pgood_comp = 1'b1;
+    repeat (QUAL_CYCLES_TB - 2) drive_cycle();
+    #(DRIVE_OFFSET_NS) pwm_sync = 1'b1;
+    repeat (2) @(posedge clk);
+    do_reset_pwm_high();
+    repeat (QUAL_CYCLES_TB) drive_cycle();
+    repeat (2) @(posedge clk);
+
+    /*
+    Group 11: a rail dip or S_RUN exit on the clock of a cycle boundary.
+    ---
+    The count is run to QUAL_CYCLES_TB-3, then a cycle is driven whose falling
+    edge lands on the same clock as the comparator dropping. The count must
+    restart, not advance, so the following QUAL_CYCLES_TB-1 cycles must not
+    qualify the rail and one more must. The same is repeated with run_active
+    dropping on the boundary instead of the comparator.
+    */
+
+    #(DRIVE_OFFSET_NS) pgood_comp = 1'b0;
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS) pgood_comp = 1'b1;
+    repeat (QUAL_CYCLES_TB - 3) drive_cycle();
+    drive_cycle_dip(1'b1, 1'b0);
+    #(DRIVE_OFFSET_NS) pgood_comp = 1'b1;
+    repeat (QUAL_CYCLES_TB - 1) drive_cycle();
+    drive_cycle();
+    repeat (2) @(posedge clk);
+
+    #(DRIVE_OFFSET_NS) pgood_comp = 1'b0;
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS) pgood_comp = 1'b1;
+    repeat (QUAL_CYCLES_TB - 3) drive_cycle();
+    drive_cycle_dip(1'b0, 1'b1);
+    #(DRIVE_OFFSET_NS) run_active = 1'b1;
+    repeat (QUAL_CYCLES_TB - 1) drive_cycle();
+    drive_cycle();
+    repeat (2) @(posedge clk);
+
     finish_run("normal end");
 
```

Agent's note: Nothing was compiled or simulated, since I cannot run tools here, so the gate has to judge it. The testbench budget is about 360 of the 500-clock watchdog by my estimate. The closure section starts with the required `// Gap closure: groups 1, 2, 3 of the pgood_gen gap decisions` line. The reference model reads only checker ports. It resets synchronously, while the RTL reset may be asynchronous, but the testbench holds reset for 3 clocks, so the two agree after release. I assumed only that PGOOD is low unless the count is at QUAL_CYCLES. I did not assume PGOOD must be high whenever the count is at QUAL_CYCLES, because I could not confirm the output expression. If the rise is not meant to follow the count, a stronger PGOOD-high check could be added. If the gate's PROCASSINIT or lint run flags the new always_ff block, its Purpose block and layout follow the house rules, so check the variable declarations first.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 10 turns, 160477 in / 29096 out, $0.5

Testbench on the real RTL with the new checkers: survived, 9 SVA covers hit.
