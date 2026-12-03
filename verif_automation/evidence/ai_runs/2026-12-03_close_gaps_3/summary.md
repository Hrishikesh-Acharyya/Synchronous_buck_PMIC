# Gap closure for `fault_arbiter` - 2026-12-03 - commit 9f9b53c

Scratch run: `2026-12-03_170405_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | fault_arbiter.152.SDL.1 | stimulus_added | - |

- group 1: A stimulus gap, not a checker gap. cp_sync is not a port of the checker, so no checker can see the comparator history. The testbench's reference model already clears its history while idle and compares the counts on every edge. I added testbench group 8, between groups 6 and 7. It holds cp_sync high with pwm_sync low for BLANK_CLKS_TB+2 clocks in an active state, so the lookback fills with faults. It then drops to idle with cp_sync still high, which is the CP-synchroniser-resets-high case. It re-enters the same state and takes the first pwm_sync rise one clock after entry, inside the blanking window. The model expects that sample to read no-fault. If 'cp_delay <= 0' is deleted, the stale faults enter the fresh window, the sample reads 1, and the model's count check fails (count 1 against expected 0). The group runs once for S_RUN and once for S_SS, with clean cycles afterwards. Existing group 4 missed the fault because its history was already all zeros before the idle period.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/protect/fault_arbiter_tb.sv
+++ b/tb/protect/fault_arbiter_tb.sv
@@ -862,4 +862,44 @@
     tick(2);
 
+    /*
+    Group 8: stale comparator history across the idle clear (gap group 1).
+    ---
+    The comparator lookback is filled with faults while a state is active
+    (cp_sync high for more than BLANK_CLKS_TB clocks, pwm_sync low), the state
+    is dropped with cp_sync still high - the case of the CP synchroniser
+    resetting high - and re-entered, with the first rise one clock after
+    entry, well inside BLANK_CLKS_TB. The idle clear must have emptied the
+    lookback, so that sample reads no-fault; a lookback that kept its stale
+    faults would count it, and the reference model sees the difference in the
+    count. Done once for S_RUN and once for S_SS, each with the count
+    drained afterwards.
+    */
+
+    set_trips(WINDOW_RUN_TB, WINDOW_SS_TB);
+    set_state(1'b0, 1'b1);
+    drv_cp  = 1'b1;
+    drv_pwm = 1'b0;
+    drive();
+    tick(BLANK_CLKS_TB + 2);
+    set_state(1'b0, 1'b0);
+    tick(2);
+    set_state(1'b0, 1'b1);
+    pwm_cycle(1'b1, 1);
+    pwm_cycles(2, 1'b0);
+    set_state(1'b0, 1'b0);
+    tick(2);
+    set_state(1'b1, 1'b0);
+    drv_cp  = 1'b1;
+    drv_pwm = 1'b0;
+    drive();
+    tick(BLANK_CLKS_TB + 2);
+    set_state(1'b0, 1'b0);
+    tick(2);
+    set_state(1'b1, 1'b0);
+    pwm_cycle(1'b1, 1);
+    pwm_cycles(2, 1'b0);
+    set_state(1'b0, 1'b0);
+    tick(2);
+
        /*
     Group 7: PRBS comparator noise.
```

Agent's note: Nothing was simulated, so the new group has not been run against the mutant. Two points to check. (1) I assumed the lookback register holds stale ones when the idle clear is missing. That holds whether it freezes or keeps shifting while idle, because cp_sync stays high through the idle period. (2) Whether the gate accepts my copy of the testbench depends on trailing whitespace. I rewrote the whole file by hand, since no copy tool was available, and couldn't see the exact trailing spaces on a few existing lines, around the model block and its blank lines. Only insertions were intended: the new Group 8 block sits before Group 7 in the file. I didn't renumber the existing groups, because that would change existing lines. The group is called 'Group 8' but runs before 'Group 7'. No checker file was written, because cp_sync is not a checker port.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 8 turns, 120206 in / 16265 out, $0.366

Testbench on the real RTL with the new checkers: survived, 23 SVA covers hit.
