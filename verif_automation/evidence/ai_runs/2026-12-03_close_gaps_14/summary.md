# Gap closure for `fault_LED` - 2026-12-03 - commit 8249430

Scratch run: `2026-12-03_181637_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | fault_LED.97.BDL.1, fault_LED.97.CSK.1, fault_LED.99.SDL.1, fault_LED.100.SDL.1, fault_LED.189.CSK.1, fault_LED.189.SDL.1, fault_LED.209.CSK.1, fault_LED.209.SDL.1, fault_LED.224.CSK.1, fault_LED.224.SDL.1 | checker_and_stimulus | a_blink_timebase_clear_in_reset, c_blink_timebase_clear_in_reset |
| 2 | fault_LED.100.CST.1 | checker_and_stimulus | a_blink_timebase_clear_in_reset |
| 3 | fault_LED.195.SDL.1, fault_LED.195.AIM.7, fault_LED.195.AIM.62, fault_LED.191.AIM.70 | stimulus_added | a_red1_dark_when_clean, a_red1_solid_on_latch |
| 4 | fault_LED.191.AIM.55, fault_LED.191.AIM.82, fault_LED.191.AIM.14 | stimulus_added | a_red1_solid_on_latch, a_red1_blinks_on_strikes |
| 5 | fault_LED.193.AIM.15, fault_LED.193.AIM.30, fault_LED.193.AIM.60, fault_LED.193.AIM.76 | stimulus_added | a_red1_blinks_on_strikes |
| 6 | fault_LED.133.AIM.57, fault_LED.149.AIM.35, fault_LED.149.AIM.42, fault_LED.149.AIM.63, fault_LED.149.AIM.75 | stimulus_added | a_green_shows_healthy_running |
| 7 | fault_LED.162.AIM.58, fault_LED.163.AIM.10, fault_LED.163.AIM.28, fault_LED.163.AIM.54, fault_LED.163.AIM.59, fault_LED.163.AIM.85 | stimulus_added | a_pgood_led_follows_pgood |
| 8 | fault_LED.209.AIM.49, fault_LED.210.AIM.45, fault_LED.210.AIM.48, fault_LED.210.AIM.71, fault_LED.210.AIM.84, fault_LED.210.AIM.86 | stimulus_added | a_red2_follows_otp |
| 9 | fault_LED.225.AIM.24, fault_LED.225.AIM.27, fault_LED.225.AIM.33, fault_LED.225.AIM.41 | stimulus_added | a_red3_follows_uvlo |

- group 1: TB group 8 holds strikes, OTP, UVLO and pgood live, waits for Red_LED1 to rise, then resets mid-run, with a second reset while Green is lit. The existing a_all_leds_dark_in_reset then sees a lit LED at the first in-reset edge if a red clear is missing. The new a_blink_timebase_clear_in_reset needs counter==0 and blink==0 at every in-reset edge, and the reset lands with the counter part-way through a lit half, so a missing counter or blink clear fails it.

- group 2: The same property requires blink low in reset, so blink<=1'b1 in the reset branch fails it. The post-reset dark half-period is then tied to the existing blink properties, and TB group 8 keeps strikes live through reset release.

- group 3: TB group 9 clears the strikes right after Red_LED1 rises (wait_red1_lit), and clears each latch path with strikes at zero while Red_LED1 is solid. The existing a_red1_dark_when_clean needs Red_LED1 dark on the next clock, so a held or stretched LED, or a sticky latch, fails it.

- group 4: TB group 10 drives a latch with strike_level 0 through both paths, a latch with OTP live, a latch with UVLO live, and strike levels 3 and 2 with no latch for 3 half-periods. The existing solid and blink properties fail for each of the three mutants.

- group 5: TB group 11 holds strikes 1 to 3 in the hiccup off-time (ss and run both low), in soft-start, in run with OTP live, in run with UVLO live and in S_OFF with OTP. Each hold lasts 3 half-periods. The existing blink property compares Red_LED1 with the blink one edge back, so it fails on suppression, solid-when-stopped, and the one-strike-only mutants.

- group 6: TB group 12 drives UVLO and OTP live during soft-start, a clean soft-start with and without strikes, run with strikes, the off-time with strikes, run followed by a stop, and the latch with the converter stopped. The existing Green property is two-directional, so it fails when Green is lit while stopped, held dark in a retry soft-start, or lit through a fault during soft-start.

- group 7: TB group 13 drives pgood low from the start of run, drops and restores it in run, raises it in soft-start and in S_OFF, and drops it while stopped after it was lit. The existing follow property fails each of the six mutants (gating, hold, latch-on, soft-start mask, forced in run, held through dropouts).

- group 8: TB group 14 drives OTP while stopped and its clearing while stopped, OTP with each latch path, OTP with strikes, then clears OTP while the latch or strikes stay set, and clears it after a stop from run. A loop of 1-clock OTP and UVLO pulses sweeps their edges across every blink counter phase. The existing follow property fails each of the five mutants.

- group 9: TB group 15 drives UVLO in S_OFF, in soft-start, with each latch path, and clearing while stopped, including after a stop from run. The existing follow property fails the suppressed-by-latch, soft-start mask, run-only and stretched mutants.

## Checker additions

```diff
--- a/sva/status/fault_LED_sva.sv
+++ b/sva/status/fault_LED_sva.sv
@@ -449,4 +449,44 @@
 */
 
+// Gap closure: groups 1, 2 of the fault_LED gap decisions
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 9 (gap groups 1 and 2):
+         The blink timebase is cleared by reset: the counter at zero and blink
+         low at every edge while rst_n is low. Group 1 of the gap decisions
+         covers a reset that leaves the counter or blink at the value they
+         held; group 2 covers blink coming out of reset high, which would make
+         Red_LED1 start on a lit half-period instead of a dark one. Carries no
+         disable iff, for the same reason as group 1: reset is the condition
+         under test.
+
+         The cover asks for a reset with an indicator input live, so the
+         property is seen against a timebase that was running with something
+         to display rather than a reset at time zero.
+*/
+
+property p_blink_timebase_clear_in_reset;
+
+  @(posedge clk)
+    (!rst_n) |-> ((dut_blink_counter == '0) && !dut_blink);
+
+endproperty
+
+a_blink_timebase_clear_in_reset: assert property (p_blink_timebase_clear_in_reset)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_blink_timebase_clear_in_reset: in reset with blink_counter=%0d blink=%b",
+      dut_blink_counter, dut_blink));
+
+  end
+
+c_blink_timebase_clear_in_reset: cover property (@(posedge clk)
+                                   (!rst_n) && (otp_state || uvlo_state || (strike_level != '0)));
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/status/fault_LED_tb.sv
+++ b/tb/status/fault_LED_tb.sv
@@ -65,4 +65,10 @@
 //                6.25 M. Four clocks puts a full blink period at eight.
 localparam int      BLINK_HALF_TB   = 4;
+
+// ST_*: strike levels used by the gap-closure groups, at the strike counter's width
+localparam logic [STRIKE_W-1:0] ST_NONE  = '0;
+localparam logic [STRIKE_W-1:0] ST_ONE   = STRIKE_W'(1);
+localparam logic [STRIKE_W-1:0] ST_TWO   = STRIKE_W'(2);
+localparam logic [STRIKE_W-1:0] ST_THREE = STRIKE_W'(3);
 
 logic clk;
@@ -227,4 +233,55 @@
 
 
+task automatic drive_state(
+    input logic [STRIKE_W-1:0] k_strikes,
+    input logic                k_ss,
+    input logic                k_run,
+    input logic                k_pgood,
+    input logic                k_otp,
+    input logic                k_uvlo,
+    input logic                k_lstate,
+    input logic                k_lassert,
+    input int                  k_clks
+);
+
+    /*
+    Purpose:
+    ---
+    drive_state: applies a complete input vector one offset after the current
+    clock edge, then holds it for k_clks clocks. Used by the gap-closure
+    groups, which move several inputs at once.
+    */
+
+    #(DRIVE_OFFSET_NS);
+    strike_level = k_strikes;
+    ss_active    = k_ss;
+    run_active   = k_run;
+    pgood        = k_pgood;
+    otp_state    = k_otp;
+    uvlo_state   = k_uvlo;
+    latch_state  = k_lstate;
+    latch_assert = k_lassert;
+    repeat (k_clks) @(posedge clk);
+
+endtask
+
+
+task automatic wait_red1_lit();
+
+    /*
+    Purpose:
+    ---
+    wait_red1_lit: returns on the first clock edge after Red_LED1 has risen,
+    having first waited for it to be dark. The blink is then at the start of
+    a lit half-period with the counter part-way through it, never at a wrap.
+    Only call with strikes outstanding and no latch, or it never returns.
+    */
+
+    while (Red_LED1) @(posedge clk);
+    while (!Red_LED1) @(posedge clk);
+
+endtask
+
+
 initial begin
 
@@ -354,4 +411,152 @@
     repeat (2 * BLINK_HALF_TB) @(posedge clk);
 
+    /*
+    Group 8: reset applied mid-run with the indicators lit.
+    ---
+    Gap group 1 and 2. Every earlier reset finds the indicators dark, which a
+    two-state simulator also holds at zero from time zero. Here Red_LED1 has
+    just risen with the blink counter part-way through a lit half-period, and
+    Red_LED2, Red_LED3 and pgood_LED are lit, when reset arrives and is held
+    with the inputs still live. A second reset catches Green lit. After
+    release the blink must restart from the dark half-period.
+    */
+    drive_state(ST_ONE, 1'b0, 1'b1, 1'b1, 1'b1, 1'b1, 1'b0, 1'b0, 2);
+    wait_red1_lit();
+    do_reset();
+    repeat (2 * BLINK_HALF_TB) @(posedge clk);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 4);
+    do_reset();
+    repeat (BLINK_HALF_TB) @(posedge clk);
+
+    /*
+    Group 9: Red_LED1 going dark again.
+    ---
+    Gap group 3. The strikes clear just after Red_LED1 rises, with most of the
+    lit half-period still to run, and it must fall on the next clock. Then the
+    same for a latch with no strikes, once through each latch path.
+    */
+    drive_state(ST_ONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1);
+    wait_red1_lit();
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 4);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b1, 4);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 4);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b1, 1'b0, 4);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 4);
+
+    /*
+    Group 10: latch and strike level combinations.
+    ---
+    Gap group 4. A latch with no strikes and OTP live, through each latch path,
+    a latch with UVLO live, then strike levels 3 and 2 with no latch, which
+    must blink rather than show solid.
+    */
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b1, 1'b0, 1'b0, 1'b1, 4);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b1, 1'b0, 1'b1, 1'b0, 4);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b1, 1'b0, 1'b1, 4);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_THREE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 3 * BLINK_HALF_TB);
+    drive_state(ST_TWO, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 3 * BLINK_HALF_TB);
+
+    /*
+    Group 11: the strike blink in every state and with faults live.
+    ---
+    Gap group 5. Strikes outstanding in the hiccup off-time, in soft-start, and
+    in run with OTP and with UVLO live, at strike levels 1 to 3. Each is held
+    for more than a blink period so both halves are seen.
+    */
+    drive_state(ST_TWO, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3 * BLINK_HALF_TB);
+    drive_state(ST_ONE, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3 * BLINK_HALF_TB);
+    drive_state(ST_TWO, 1'b0, 1'b1, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 3 * BLINK_HALF_TB);
+    drive_state(ST_THREE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b1, 1'b0, 1'b0, 3 * BLINK_HALF_TB);
+    drive_state(ST_TWO, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 3 * BLINK_HALF_TB);
+
+    /*
+    Group 12: Green in every state.
+    ---
+    Gap group 6. A fault live during soft-start, a retry soft-start with
+    strikes outstanding, and the converter stopping from run, from a retry and
+    with the latch set: Green must be lit exactly when switching with nothing
+    live, and go dark the clock after the converter stops.
+    */
+    drive_state(ST_NONE, 1'b1, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b1, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_ONE, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_ONE, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_ONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+
+    /*
+    Group 13: pgood_LED in every state.
+    ---
+    Gap group 7. pgood low from the start of run, then dropping out and
+    returning while running, then raised in soft-start and with the converter
+    stopped, and dropped while stopped after being lit.
+    */
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 2);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 2);
+    drive_state(ST_NONE, 1'b1, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 2);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 2);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+
+    /*
+    Group 14: Red_LED2 in every state.
+    ---
+    Gap group 8. OTP while the converter is stopped, clearing while stopped,
+    OTP with each latch path and with strikes outstanding and then clearing
+    while those stay set, OTP clearing after a stop from run, and a train of
+    short OTP and UVLO pulses whose edges fall at every phase of the blink
+    counter.
+    */
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 1'b1, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b1, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b1, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_ONE, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_ONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    repeat (2 * BLINK_HALF_TB) begin
+
+        drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1);
+        drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b1, 1'b0, 1'b0, 1);
+        drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b0, 1'b0, 1'b0, 1);
+
+    end
+
+    /*
+    Group 15: Red_LED3 in every state.
+    ---
+    Gap group 9. UVLO while the converter is stopped, in soft-start, with each
+    latch path, and clearing while stopped, including after a stop from run.
+    */
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b1, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b1, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b1, 1'b1, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b1, 1'b1, 1'b0, 1'b1, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b1, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 3);
+    drive_state(ST_NONE, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 1'b0, 2);
+
     finish_run("normal end");
 
```

Agent's note: Nothing was compiled or simulated, so the gate has to confirm the build. In the checker I added one PAC group (gap groups 1 and 2) and left every existing line unchanged. Groups 3 to 9 are stimulus gaps: the existing checkers already state the right claims and the testbench never drove the situations. Testbench additions are insertions only: a ST_* localparam block, the tasks drive_state and wait_red1_lit, and groups 8 to 15 before finish_run. Two things to watch. (1) Run length: the groups add about 350 clocks to the roughly 150 already there. WATCHDOG_NS is 20000 ns and I did not touch it. At a 20 ns clock (50 MHz, which I inferred from ms_to_clks(125) = 6.25 M) that is about 1000 clocks in total, so there is margin, but I could not check it. If the watchdog fires, trim the 3*BLINK_HALF_TB holds in groups 10 and 11. (2) STRIKE_W is assumed to be at least 2 so that ST_THREE fits. wait_red1_lit never returns if called without strikes outstanding. It is called only with strike level 1 and no latch.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 11 turns, 191789 in / 37064 out, $0.609

Testbench on the real RTL with the new checkers: survived, 13 SVA covers hit.
