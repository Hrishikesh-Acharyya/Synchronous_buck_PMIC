# Gap closure for `hiccup_timer` - 2026-12-03 - commit 9f9b53c

Scratch run: `2026-12-03_170235_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | hiccup_timer.85.SDL.1 | stimulus_added | a_reset_done_low (existing), check: hiccup_done high before the reset of group 13, check: hiccup_done cleared by reset while it was high |

- group 1: Needs stimulus only. a_reset_done_low already fails if hiccup_done is high at any clock edge while rst_n is low. The testbench never reset while the flag was 1. New group 13 runs the small instance to its release, then drops rst_n mid-cycle with hiccup_active still high. A procedural check right after the async clear requires hiccup_done to be 0. Reset is then held for 3 clocks. With 'hiccup_done <= 0' deleted from the reset branch, the flag stays 1 through reset. The procedural check fails at once and a_reset_done_low fails at the next edge. The group ends by releasing reset and calling leave_hiccup. The checker file is not touched.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/hiccup_timer_tb.sv
+++ b/tb/protect/hiccup_timer_tb.sv
@@ -543,4 +543,28 @@
     leave_hiccup();
 
+    /*
+    Group 13: reset while hiccup_done is high.
+    ---
+    Group 1 resets only at time zero, where hiccup_done already reads 0, and
+    group 9 resets before the release, so neither shows the flag being
+    cleared by reset itself. Here the small instance is allowed to release,
+    then reset falls mid-cycle with hiccup_active still high. hiccup_done
+    must drop at once, asynchronously, and stay low through every edge of
+    reset. Exercises a_reset_done_low with the flag set going in.
+    */
+
+    set_bases(HICCUP_BASE_W'(BASE_TB), HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS));
+    enter_hiccup(2'd1);
+    wait_done(100, clocks);
+    check(hiccup_done, "hiccup_done high before the reset of group 13");
+    rst_n = 1'b0;
+    #(SETTLE_NS);
+    check(!hiccup_done, "hiccup_done cleared by reset while it was high");
+    repeat (RESET_CLKS) @(posedge clk);
+    #(DRIVE_OFFSET_NS);
+    rst_n = 1'b1;
+    repeat (RESET_CLKS) @(posedge clk);
+    leave_hiccup();
+
     finish_run("normal end");
     
```

Agent's note: Only out/tb_additions/hiccup_timer_tb.sv was written, by insertion: group 13 sits between group 12 and finish_run. Every existing line is unchanged. I haven't run it, so the simulator is the judge. The group sets the bases back to 5 and the default, so the small instance's 10-clock interval fits its 6-bit counter. It leaves strike_level at 1, so the strike contract isn't triggered. It assigns rst_n mid-cycle, 0.1 ns after an edge, giving a real falling edge for the async clear. No RTL change is requested.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 7 turns, 93190 in / 10375 out, $0.241

Testbench on the real RTL with the new checkers: survived, 13 SVA covers hit.
