# Gap closure for `reg_file` - 2026-12-07 - commit f9a8a0c

Scratch run: `2026-12-07_105315_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.854.AIM.117, reg_file.854.AIM.118, reg_file.854.AIM.119, reg_file.854.AIM.145, reg_file.854.AIM.88, reg_file.866.AIM.200, reg_file.868.AIM.364, reg_file.868.CSK.1, reg_file.870.AIM.363, reg_file.873.AIM.361 | checker_and_stimulus | c_refused_from_clear_trip_ss, c_refused_from_clear_max_strikes, c_refused_from_clear_max_on, c_refused_from_clear_hiccup, c_refused_from_clear_cyc_step, c_keyed_max_on_without_strikes, c_keyed_clean_without_hiccup |

- group 1: Mostly stimulus. The existing a_write_rejected_matches_decision, a_only_written_thresholds_change and the scoreboard already catch these faults, but the old tests never drove the situation.

- AIM.117, 118, 119, 145 and 88 (a dirty bit missing from the 'written' test): keyless_threshold_writes refuses every row, so write_rejected is already high after the first row and a lost flag looks right. The new test keyless_refusal_raises_flag puts an accepted keyed write-back of trip_run in S_OFF before each single-register keyless write. That clears write_rejected, so the refusal has to raise it. If the register's dirty bit is ignored, write_rejected stays low, and a_write_rejected_matches_decision and the scoreboard (STATUS bit 7) fail.
- AIM.363 and AIM.361 (a stale temp committed): the new test stale_temps_not_committed first writes the whole bank keyless with values that differ from the live ones, which leaves stale temps. It then sends a keyed S_OFF frame that starts at max_on, clean_run_target or another register, wraps to the write key at 0x4F and ends on trip_run. The registers below the start are unwritten, and a stale temp that reaches a live register fails a_only_written_thresholds_change and the scoreboard.

I added no assertion. I added covers to the checker's closure section to show the situations are driven: c_refused_from_clear_* and the two c_keyed_* covers.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1944,4 +1944,50 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (a refusal flagged from a clear flag, a keyed commit that leaves a stale temp alone)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1k (gap group 1, "a threshold was
+         written" per register): no new assertion. a_write_rejected_matches_decision
+         already demands write_rejected == the contract's decision at every
+         commit that has a dirty bit, and a_only_written_thresholds_change
+         already demands that an unwritten threshold stays put. What was
+         missing was a refusal that has to RAISE write_rejected (it was already
+         high from the previous refusal, so a register whose write is not
+         counted as a write looked right), and a keyed commit that leaves a
+         register unwritten while its staged temp holds an old, different
+         value. These covers state that each is now driven:
+           - write_rejected low, then a keyless transaction that wrote only
+             trip_ss, only max_strikes, only max_on, only hiccup_base or only
+             cycles_per_step
+           - a keyed commit that wrote max_on without max_strikes, and one
+             that wrote clean_run_target without hiccup_base
+*/
+
+c_refused_from_clear_trip_ss:     cover property (@(posedge clk) disable iff (!rst_n)
+                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
+                                    && (dut_temp_dirty == 11'b000_0000_0010));
+c_refused_from_clear_max_strikes: cover property (@(posedge clk) disable iff (!rst_n)
+                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
+                                    && (dut_temp_dirty == 11'b000_0000_0100));
+c_refused_from_clear_max_on:      cover property (@(posedge clk) disable iff (!rst_n)
+                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
+                                    && (dut_temp_dirty == 11'b000_0000_1000));
+c_refused_from_clear_hiccup:      cover property (@(posedge clk) disable iff (!rst_n)
+                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
+                                    && (dut_temp_dirty == 11'b000_0111_0000));
+c_refused_from_clear_cyc_step:    cover property (@(posedge clk) disable iff (!rst_n)
+                                    integrity_OK && !dut_write_rejected && !dut_unlock_armed
+                                    && (dut_temp_dirty == 11'b000_1000_0000));
+c_keyed_max_on_without_strikes:   cover property (@(posedge clk) disable iff (!rst_n)
+                                    integrity_OK && dut_unlock_armed && !chk_reject
+                                    && dut_temp_dirty[3] && !dut_temp_dirty[2]);
+c_keyed_clean_without_hiccup:     cover property (@(posedge clk) disable iff (!rst_n)
+                                    integrity_OK && dut_unlock_armed && !chk_reject
+                                    && chk_clean_all && !chk_hiccup_any);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
 endmodule
 
```

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/telemetry/host_if/test_host_if.py
+++ b/tb/telemetry/host_if/test_host_if.py
@@ -3721,2 +3721,119 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions ("a threshold was
+# written" register by register, and stale staged values): a refusal is only
+# seen when write_rejected has to RISE, and a stale temp is only seen when a
+# keyed commit leaves its register unwritten. Added below the earlier group 1
+# tests.
+# ------------------------------------------------------------------------------
+
+@cocotb.test()
+async def keyless_refusal_raises_flag(dut):
+
+    """
+    Purpose: Closes gap group 1 (every threshold byte counts as "a threshold
+             was written"). In keyless_threshold_writes every row is refused,
+             so write_rejected is already high from the first row and a
+             register whose write is not counted as a write cannot be told
+             from one that is. Here each row is PRECEDED by an accepted keyed
+             write-back of trip_run in S_OFF, which clears write_rejected, and
+             then one register (or some bytes of it) is written alone, with no
+             key: the model says "no_key" and write_rejected must rise. A
+             write test that ignores the dirty bit of trip_ss, max_strikes,
+             max_on, hiccup_base or cycles_per_step leaves it low:
+             a_write_rejected_matches_decision fails at the commit, and the
+             scoreboard (STATUS bit 7) disagrees with the model.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (description, start address, data bytes): one register or part of one,
+    # values arbitrary - the key is missing, nothing can commit
+    alone_cases = [
+        ("trip_ss alone",                 0x51, [0x05]),
+        ("max_strikes alone",             0x52, [0x01]),
+        ("max_on_limit alone",            0x53, [0x20]),
+        ("hiccup_base alone",             0x54, ai_le_bytes(100000, 3)),
+        ("hiccup_base byte 1 alone",      0x55, [0x11]),
+        ("hiccup_base byte 2 alone",      0x56, [0x01]),
+        ("cycles_per_step alone",         0x57, [0x07]),
+        ("clean_run_target alone",        0x58, ai_le_bytes(100000, 3)),
+        ("clean_run_target byte 1 alone", 0x59, [0x22]),
+        ("clean_run_target byte 2 alone", 0x5A, [0x01]),
+    ]
+
+    for description, address, data in alone_cases:
+        await ai_threshold_row(dut, model, f"clear write_rejected before: {description}", SUP_S_OFF,
+                               ADDR_WRITE_KEY, [WRITE_KEY, model.thresholds["trip_run"]], "accepted")
+        assert model.write_rejected == 0, "the keyed write-back did not clear write_rejected in the model"
+
+        await ai_threshold_row(dut, model, description, SUP_S_OFF, address, data, "no_key")
+        assert model.write_rejected == 1, f"{description}: write_rejected not raised in the model"
+
+    assert model.thresholds == THRESHOLD_DEFAULTS, \
+        f"model thresholds {model.thresholds} moved from the defaults"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def stale_temps_not_committed(dut):
+
+    """
+    Purpose: Closes gap group 1 (a commit uses only what this transaction
+             wrote). A keyless frame writes the whole bank with values that
+             differ from the live ones, so every staged temp holds a stale,
+             refused value (write_rejected rises). Then a keyed frame, in
+             S_OFF, writes only the registers from one address upward - the
+             frame starts there, wraps round the 7-bit address to the write
+             key at 0x4F and ends with trip_run - so the registers below the
+             start are not written and their temps are still the stale ones:
+               - from max_on: max_strikes unwritten (a commit of max_strikes
+                 triggered by max_on alone takes the stale temp)
+               - from clean_run_target: hiccup_base, cycles_per_step and the
+                 live thresholds up to max_on unwritten (a hiccup_base commit
+                 triggered by an accepted clean_run_target write takes the
+                 stale temp)
+               - from trip_ss, max_strikes, hiccup_base and cycles_per_step:
+                 the same, one register further along each time
+             The model says "accepted" and commits only what was written. A
+             stale temp that reaches a live register fails
+             a_only_written_thresholds_change at the commit, and the
+             scoreboard disagrees with the model.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    def stale_bank_bytes():
+        # every register at the end of its range that is NOT its live value, so
+        # a stale temp always differs from the live register
+        data = []
+        for name, info in THRESHOLD_BIODATA.items():
+            value = info["min"] if model.thresholds[name] != info["min"] else info["max"]
+            data += ai_le_bytes(value, info["bytes"])
+        return data
+
+    def keyed_values(start):
+        # the registers from start upward at the middle of their range, then the
+        # write key and trip_run (also mid-range)
+        values = {ADDR_WRITE_KEY: WRITE_KEY}
+        for name, info in THRESHOLD_BIODATA.items():
+            if info["address"] == ADDR_TRIP_RUN or info["address"] >= start:
+                middle = (info["min"] + info["max"]) // 2
+                for index, byte in enumerate(ai_le_bytes(middle, info["bytes"])):
+                    values[info["address"] + index] = byte
+        return values
+
+    # starts: max_on first, then clean_run_target, then the others
+    for start in (0x53, 0x58, 0x51, 0x52, 0x54, 0x57):
+        await ai_threshold_row(dut, model, f"stale temps for a frame from {start:#04x}", SUP_S_OFF,
+                               ADDR_TRIP_RUN, stale_bank_bytes(), "no_key")
+
+        data = ai_span_frame(start, ADDR_TRIP_RUN, keyed_values(start))
+        await ai_threshold_row(dut, model, f"keyed frame from {start:#04x}", SUP_S_OFF,
+                               start, data, "accepted")
+
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was compiled or simulated here, so every claim above is unconfirmed until the script runs it. The new tests assert the model's verdict for every row and will fail on the real design if the model is wrong.

Three mutants in group 1 look unreachable from the ports: reg_file.866.AIM.200, reg_file.868.AIM.364 and reg_file.868.CSK.1.
- Each needs a keyed, accepted commit in which trip_run (dirty[0]) is not written. Another example is a commit that wrote only trip_ss, or only S_OFF-only registers.
- The write key sits at 0x4F and a burst reaches it only by the next byte, which is always 0x50 (trip_run). The key is strobed only when the next byte completes, and a lone key byte is never strobed.
- So any accepted commit already has dirty[0] set, and these mutants behave like the original design.
- They would only be reachable if a write strobe could land on or after the integrity_OK clock. Then the 0x50 byte would be dropped while the key stays armed. The existing write_strobe_at_stall_boundary test explores that boundary for aborts only. I did not try to engineer it for commits, because it depends on spi_slave timing I cannot see.
- If these three survive `make close_mutate`, I suggest treating them as equivalent mutants. The designer could also check whether the RTL lets a keyed commit happen without trip_run.

I changed no existing line in the checker or the testbench.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 15 turns, 742999 in / 23181 out, $0.728

Testbench on the real RTL with the new checkers: survived, 137 SVA covers hit.
