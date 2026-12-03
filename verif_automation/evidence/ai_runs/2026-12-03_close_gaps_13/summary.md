# Gap closure for `fault_cause` - 2026-12-03 - commit ec52de2

Scratch run: `2026-12-03_174407_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | fault_cause.118.AIM.15, fault_cause.118.AIM.57, fault_cause.118.AIM.90, fault_cause.205.AIM.115, fault_cause.205.AIM.46, fault_cause.206.AIM.10, fault_cause.206.AIM.63, fault_cause.206.AIM.76, fault_cause.206.AIM.93, fault_cause.207.AIM.62, fault_cause.207.AIM.94 | stimulus_added | a_capture_while_running, a_time_at_episode_start |
| 2 | fault_cause.118.AIM.60, fault_cause.205.AIM.87, fault_cause.206.AIM.18 | stimulus_added | a_capture_while_running, a_time_moves_by_known_path |
| 3 | fault_cause.205.AIM.56, fault_cause.206.AIM.7, fault_cause.208.AIM.37, fault_cause.139.AIM.100, fault_cause.138.AIM.70 | stimulus_added | a_capture_while_running, a_time_at_episode_start, a_time_moves_by_known_path |
| 4 | fault_cause.104.AIM.108, fault_cause.203.AIM.40, fault_cause.211.AIM.52, fault_cause.211.AIM.67, fault_cause.138.AIM.73, fault_cause.211.AIM.104 | stimulus_added | a_hold_when_stopped, a_time_moves_by_known_path |
| 5 | fault_cause.165.AIM.2, fault_cause.165.AIM.96, fault_cause.197.AIM.61, fault_cause.197.AIM.83 | stimulus_added | a_read_clears |
| 6 | fault_cause.138.AIM.17, fault_cause.206.AIM.95 | stimulus_added | a_time_moves_by_known_path, a_capture_while_running |

- group 1: New group 10 raises pairs of causes on one clock for one clock, from an empty record in S_RUN, via same_clock/pulse_mask. It covers the CPLD trip with OC, UVLO and OTP, and an analog OVP trip with OC, UVLO and OTP. It also covers OC+UVLO, OC+OTP, UVLO+OTP, and two sets of four causes. The existing a_capture_while_running equation (fault_reg == past fault_reg | past causes) fails if any mutant masks a cause by another live one or captures one cause per clock. The pulse is one clock, so a priority chain cannot catch up on the next clock. No new checker was needed.

- group 2: New group 11 runs episode_pair for all 20 ordered pairs of the five single causes, with no read between and different timestamps. Each second cause must be added to the first, which includes UVLO second, a lower-priority cause after a higher one, and OVP after any cause. a_capture_while_running fails when a mutant drops the second cause.

- group 3: New group 12 puts every cause alone into an empty record in S_SS, so OTP, UVLO and OVP capture and the episode stamp (including UVLO) are checked there. It then adds second causes in S_SS. It also runs a retry: a cause in S_RUN, then S_SS with a new cause at a new timestamp on a non-empty record. a_time_at_episode_start catches a missing stamp. a_time_moves_by_known_path catches a re-stamp on a non-empty record.

- group 4: New group 13 raises every cause while stopped, held for three clocks, on an empty record and on a non-empty one. This catches a captured OVP or LATCH bit and an episode stamp taken while stopped, because fault_time may not change then. It also lets OTP clear while stopped after being recorded. stopped_after_trip records a latch trip while running, stops the converter with the trip still held, and layers UVLO, OTP and OC on top. The gates are held open by the latch_state or latch_assert mutants. a_hold_when_stopped ($stable) and the time-path check fail on any change.

- group 5: New group 14 runs read_on_cause: the host read lands on the same clock a cause is first live, with an empty record, for each of the five causes. This exposes a capture beating the clear for fault_time or fault_reg, or a clear that only runs on a non-empty record. It also reads a non-empty record with the converter stopped and a non-zero fault_time. a_read_clears requires both fault_reg and fault_time to be zero after any read, so it fails on a stopped-only or running-only clear.

- group 6: An OVP-only record followed by each other cause at a later timestamp is part of group 11 (OVP first, four orders). fault_time must stay put, which a_time_moves_by_known_path enforces. Group 15 records UVLO in S_RUN. UVLO then goes away, the converter stops and restarts through S_SS with Vin healthy, and the UVLO bit must still be set. a_capture_while_running fails if the bit is withdrawn.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/fault_cause_tb.sv
+++ b/tb/telemetry/fault_cause_tb.sv
@@ -292,4 +292,138 @@
 endtask
 
+task automatic set_causes(input logic [FAULT_CAUSE_W-1:0] mask);
+
+    /*
+    Purpose:
+    ---
+    set_causes: drive the cause inputs from a mask laid out like fault_reg -
+    [0] window_trip, [1] uvlo_state, [2] otp_state, [3] the CPLD's own trip
+    (latch_assert with latch_state reading back set), [4] an analog OVP trip
+    (latch_state alone). Takes effect just after the next edge and is held
+    until the next call, so several causes rise on the same clock.
+    */
+
+    @(posedge clk);
+    #(DRIVE_OFFSET_NS);
+    window_trip  = mask[0];
+    uvlo_state   = mask[1];
+    otp_state    = mask[2];
+    latch_assert = mask[3];
+    latch_state  = mask[3] || mask[4];
+
+endtask
+
+task automatic pulse_mask(input logic [FAULT_CAUSE_W-1:0] mask);
+
+    /*
+    Purpose:
+    ---
+    pulse_mask: the causes in the mask high together for exactly one sampled
+    clock, then all low. One clock, so a DUT that takes one cause per clock
+    cannot catch up on the next.
+    */
+
+    set_causes(mask);
+    set_causes('0);
+
+endtask
+
+task automatic same_clock(input logic [FAULT_CAUSE_W-1:0] mask,
+                          input logic [TIMESTAMP_W-1:0]   ms);
+
+    /*
+    Purpose:
+    ---
+    same_clock: from an empty record, raise the causes in the mask on one
+    clock at timestamp ms, then read the record away.
+    */
+
+    set_time(ms);
+    pulse_mask(mask);
+    host_read();
+
+endtask
+
+task automatic episode_pair(input logic [FAULT_CAUSE_W-1:0] first,
+                            input logic [FAULT_CAUSE_W-1:0] second,
+                            input logic [TIMESTAMP_W-1:0]   ms_first,
+                            input logic [TIMESTAMP_W-1:0]   ms_second);
+
+    /*
+    Purpose:
+    ---
+    episode_pair: one cause, a quiet clock, a different cause at a later
+    timestamp, no read between - the second must join the first and the
+    timestamp must stay at the first's. Then the record is read away.
+    */
+
+    set_time(ms_first);
+    pulse_mask(first);
+    set_time(ms_second);
+    pulse_mask(second);
+    host_read();
+
+endtask
+
+task automatic read_on_cause(input logic [FAULT_CAUSE_W-1:0] mask);
+
+    /*
+    Purpose:
+    ---
+    read_on_cause: the host read lands on the very clock the causes in the
+    mask are first live, with the record empty. The read wins on that edge.
+    */
+
+    set_causes(mask);
+    fault_reg_read_done = 1'b1;
+    set_causes('0);
+    fault_reg_read_done = 1'b0;
+
+endtask
+
+task automatic stopped_hold(input logic [FAULT_CAUSE_W-1:0] mask,
+                            input logic [TIMESTAMP_W-1:0]   ms);
+
+    /*
+    Purpose:
+    ---
+    stopped_hold: with the converter stopped and the record empty, hold the
+    causes in the mask for three clocks at timestamp ms; nothing may be
+    captured and no timestamp taken. Then a read, to leave the record clean.
+    */
+
+    set_time(ms);
+    set_causes(mask);
+    repeat (2) @(posedge clk);
+    set_causes('0);
+    host_read();
+
+endtask
+
+task automatic stopped_after_trip(input logic [FAULT_CAUSE_W-1:0] trip,
+                                  input logic [TIMESTAMP_W-1:0]   ms);
+
+    /*
+    Purpose:
+    ---
+    stopped_after_trip: a latch trip captured while running, the converter
+    then stops with the trip still held (latch_assert and latch_state stay
+    high until reset), and other causes rise one after another on top of it.
+    The trip's own bit is the only one that may be in the record. Then a read.
+    */
+
+    set_state(1'b0, 1'b1);
+    set_time(ms);
+    set_causes(trip);
+    repeat (2) @(posedge clk);
+    set_state(1'b0, 1'b0);
+    set_causes(trip | 5'b00010);
+    set_causes(trip | 5'b00100);
+    set_causes(trip | 5'b00001);
+    set_causes('0);
+    host_read();
+
+endtask
+
 
 initial begin
@@ -463,4 +597,170 @@
     repeat (2) @(posedge clk);
 
+    /*
+    Group 10: two or more causes on the same clock.
+    ---
+    From an empty record in S_RUN, every pair of causes that can be live
+    together rises on one clock for one clock (the CPLD trip with each of the
+    others, an analog OVP trip with each of the others, and the four
+    non-latch causes pairwise), then four causes at once. Each cause must be
+    recorded whatever else is live. Exercises a_capture_while_running and
+    a_time_at_episode_start; closes gap group 1.
+    */
+
+    set_state(1'b0, 1'b1);
+    same_clock(5'b00011, 24'd700);
+    same_clock(5'b00101, 24'd701);
+    same_clock(5'b01001, 24'd702);
+    same_clock(5'b10001, 24'd703);
+    same_clock(5'b00110, 24'd704);
+    same_clock(5'b01010, 24'd705);
+    same_clock(5'b10010, 24'd706);
+    same_clock(5'b01100, 24'd707);
+    same_clock(5'b10100, 24'd708);
+    same_clock(5'b10111, 24'd709);
+    same_clock(5'b01111, 24'd710);
+
+    /*
+    Group 11: a cause added to a record that already holds one.
+    ---
+    Every ordered pair of different causes, one at a time, at different
+    timestamps with no read between: the second must be added to the first
+    whichever order they come in, and the timestamp must stay at the first
+    cause's. An OVP-only record followed by each other cause is among them.
+    Exercises a_capture_while_running and a_time_moves_by_known_path; closes
+    gap groups 2 and 6 (OVP-only episode).
+    */
+
+    episode_pair(5'b00001, 5'b00010, 24'd1000, 24'd1001);
+    episode_pair(5'b00001, 5'b00100, 24'd1004, 24'd1005);
+    episode_pair(5'b00001, 5'b01000, 24'd1008, 24'd1009);
+    episode_pair(5'b00001, 5'b10000, 24'd1012, 24'd1013);
+    episode_pair(5'b00010, 5'b00001, 24'd1016, 24'd1017);
+    episode_pair(5'b00010, 5'b00100, 24'd1020, 24'd1021);
+    episode_pair(5'b00010, 5'b01000, 24'd1024, 24'd1025);
+    episode_pair(5'b00010, 5'b10000, 24'd1028, 24'd1029);
+    episode_pair(5'b00100, 5'b00001, 24'd1032, 24'd1033);
+    episode_pair(5'b00100, 5'b00010, 24'd1036, 24'd1037);
+    episode_pair(5'b00100, 5'b01000, 24'd1040, 24'd1041);
+    episode_pair(5'b00100, 5'b10000, 24'd1044, 24'd1045);
+    episode_pair(5'b01000, 5'b00001, 24'd1048, 24'd1049);
+    episode_pair(5'b01000, 5'b00010, 24'd1052, 24'd1053);
+    episode_pair(5'b01000, 5'b00100, 24'd1056, 24'd1057);
+    episode_pair(5'b01000, 5'b10000, 24'd1060, 24'd1061);
+    episode_pair(5'b10000, 5'b00001, 24'd1064, 24'd1065);
+    episode_pair(5'b10000, 5'b00010, 24'd1068, 24'd1069);
+    episode_pair(5'b10000, 5'b00100, 24'd1072, 24'd1073);
+    episode_pair(5'b10000, 5'b01000, 24'd1076, 24'd1077);
+
+    /*
+    Group 12: causes during soft start.
+    ---
+    In S_SS, each cause alone from an empty record (the episode is stamped
+    there, UVLO included), then second causes added in S_SS, then a retry:
+    a cause in S_RUN, the supervisor back in S_SS and a new cause there, with
+    the record already non-empty so the timestamp must stay. Exercises
+    a_capture_while_running, a_time_at_episode_start and
+    a_time_moves_by_known_path; closes gap group 3.
+    */
+
+    set_state(1'b1, 1'b0);
+    same_clock(5'b00001, 24'd2000);
+    same_clock(5'b00010, 24'd2001);
+    same_clock(5'b00100, 24'd2002);
+    same_clock(5'b01000, 24'd2003);
+    same_clock(5'b10000, 24'd2004);
+    episode_pair(5'b00010, 5'b00100, 24'd2100, 24'd2101);
+    episode_pair(5'b00100, 5'b10000, 24'd2104, 24'd2105);
+    episode_pair(5'b10000, 5'b00010, 24'd2108, 24'd2109);
+    set_state(1'b0, 1'b1);
+    set_time(24'd2200);
+    pulse_mask(5'b00010);
+    set_state(1'b1, 1'b0);
+    set_time(24'd2201);
+    pulse_mask(5'b00100);
+    host_read();
+
+    /*
+    Group 13: causes raised while the converter is stopped.
+    ---
+    Stopped with an empty record: each cause held three clocks, none captured
+    and no timestamp taken. Stopped with a record holding one cause: the
+    others pulse and the record holds. OTP live as the converter stops and
+    clearing while stopped: its bit stays. A latch trip held through the stop
+    (CPLD trip, then an analog OVP trip) with other causes on top: nothing
+    joins it. Exercises a_hold_when_stopped and a_time_moves_by_known_path;
+    closes gap group 4.
+    */
+
+    set_state(1'b0, 1'b0);
+    stopped_hold(5'b00001, 24'd3000);
+    stopped_hold(5'b00010, 24'd3001);
+    stopped_hold(5'b00100, 24'd3002);
+    stopped_hold(5'b01000, 24'd3003);
+    stopped_hold(5'b10000, 24'd3004);
+    set_state(1'b0, 1'b1);
+    set_time(24'd3100);
+    pulse_mask(5'b00001);
+    set_state(1'b0, 1'b0);
+    pulse_mask(5'b00010);
+    pulse_mask(5'b00100);
+    pulse_mask(5'b01000);
+    pulse_mask(5'b10000);
+    repeat (2) @(posedge clk);
+    host_read();
+    set_state(1'b0, 1'b1);
+    set_time(24'd3200);
+    set_causes(5'b00100);
+    repeat (2) @(posedge clk);
+    set_state(1'b0, 1'b0);
+    repeat (2) @(posedge clk);
+    set_causes('0);
+    repeat (3) @(posedge clk);
+    host_read();
+    stopped_after_trip(5'b01000, 24'd3300);
+    stopped_after_trip(5'b10000, 24'd3310);
+
+    /*
+    Group 14: host reads in the cases the earlier groups skip.
+    ---
+    A read on the very clock a cause is first live with the record empty (the
+    read wins, nothing is captured through it), for each cause; then a read
+    with the converter stopped and a non-empty record, which must clear the
+    record and the timestamp. Exercises a_read_clears; closes gap group 5.
+    */
+
+    set_state(1'b0, 1'b1);
+    set_time(24'd4000);
+    read_on_cause(5'b00001);
+    read_on_cause(5'b00010);
+    read_on_cause(5'b00100);
+    read_on_cause(5'b01000);
+    read_on_cause(5'b10000);
+    set_time(24'd4100);
+    pulse_mask(5'b00100);
+    set_state(1'b0, 1'b0);
+    host_read();
+    repeat (2) @(posedge clk);
+
+    /*
+    Group 15: a UVLO record across a restart.
+    ---
+    UVLO recorded in S_RUN and gone, the converter stops and comes back through
+    S_SS with Vin healthy: the UVLO bit must still be there, and the
+    timestamp too. Exercises a_capture_while_running; closes gap group 6
+    (UVLO survives soft start).
+    */
+
+    set_state(1'b0, 1'b1);
+    set_time(24'd5000);
+    pulse_mask(5'b00010);
+    set_state(1'b0, 1'b0);
+    set_state(1'b1, 1'b0);
+    repeat (3) @(posedge clk);
+    set_state(1'b0, 1'b1);
+    repeat (2) @(posedge clk);
+    host_read();
+    repeat (2) @(posedge clk);
+
     finish_run("normal end");
 
```

Agent's note: All six groups are closed with stimulus only; the existing assertions already state the right equations, so I wrote no new checker and out/sva is empty. The testbench was not compiled or simulated here, so none of it has been built or run.

- **Insertions only:** I added new tasks after pulse_cause (set_causes, pulse_mask, same_clock, episode_pair, read_on_cause, stopped_hold, stopped_after_trip) and groups 10-15 after group 9, before finish_run. No existing line was changed.
- **Watchdog budget:** WATCHDOG_NS is fixed at 1000 clocks. I estimate about 540 clocks in total, roughly 140 existing plus 400 new, so it should fit. If the run is longer than that, the watchdog will fail it.
- **Bus widths:** The new code assumes FAULT_CAUSE_W is 5 and TIMESTAMP_W is 24, matching the existing 24'd literals and the checker header's bit map. A different width would cause Verilator width errors on the 5'b and 24'd literals.
- **Mask encoding:** Mask bit 3 drives latch_assert and latch_state together, as the CPLD trip does. Mask bit 4 drives latch_state alone, which is the OVP case.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 8 turns, 124356 in / 33413 out, $0.566

Testbench on the real RTL with the new checkers: survived, 15 SVA covers hit.
