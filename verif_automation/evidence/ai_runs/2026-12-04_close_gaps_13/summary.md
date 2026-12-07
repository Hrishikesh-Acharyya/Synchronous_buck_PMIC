# Gap closure for `reg_file` - 2026-12-04 - commit 5f1305b

Scratch run: `2026-12-04_091949_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.782.SIB.2, reg_file.802.AIM.104, reg_file.802.AIM.144, reg_file.802.AIM.157, reg_file.802.AIM.325, reg_file.802.AIM.354, reg_file.802.AIM.358, reg_file.802.AIM.359, reg_file.804.AIM.172, reg_file.805.AIM.173 | checker_and_stimulus | c_keyless_trip_run_alone, c_keyless_max_strikes_alone, c_keyless_hiccup_alone, c_keyless_clean_alone, c_keyless_writeback, c_commit_disable_key_only, c_commit_both_keys, c_partial_hiccup_no_byte_0, c_partial_clean_no_byte_0, c_clean_alone_not_off, c_hiccup_last_accepted |

- group 1: These are stimulus gaps. The existing assertions (a_no_key_no_change, a_write_rejected_matches_decision, a_rejected_commit_changes_nothing, a_off_only_registers) already see the faults once the situation is driven. chk_reject is rebuilt from the contract, not read from the DUT. I added four cocotb tests and eleven covers, and no new assertion. I could not run anything, so none of it has been simulated. A burst runs upward through the bank, so a threshold byte cannot be written alone with the key held. The tests wrap the 7-bit address instead: the bytes of interest come first, then the write key at 0x4F, then one more byte so the key is strobed. (1) multibyte_partial_without_byte_0 (mutants 172, 173, SIB.2): frames start at 0x55, 0x56, 0x59 and 0x5A with the key held and S_OFF, so byte 0 is never written and the model says 'partial'. A partial rule armed by byte 0 alone accepts the commit, and a_write_rejected_matches_decision and a_rejected_commit_changes_nothing fire. (2) keyless_threshold_writes (104, 325, 358, 359, 144): each register is written alone with no key, once with a value that really changes it and once with its present value. max_strikes uses raw 1, because the earlier single_register_writes row used raw 35, which clamps back to the live 3. The S_OFF-only registers are also written back keyless, alone and together, in S_OFF, S_RUN, S_SS and S_HICCUP. A waived key commits and clears write_rejected, which a_no_key_no_change and a_write_rejected_matches_decision flag. (3) threshold_commit_with_disable_key_armed (157, 354): the disable key at 0x40 is released by the next CONTROL write, so a frame can hold it at commit only if it ends on 0x40. One frame runs from the bank to 0x40 with no write key, and the model says no_key. That fails if the disable key is taken as the write key. A second frame runs from the write key through the bank to 0x40, with both keys armed, and the model says accepted. That fails if the disable key forces a rejection. (4) clean_run_alone_and_cut_frames (SIB.2, clean_any to hiccup_any): clean_run_target is written without hiccup_base, changed in S_RUN (must be refused), written back (accepted) and changed in S_OFF (accepted). Frames cut after hiccup_base or cycles_per_step are accepted in S_OFF and as write-backs in S_RUN. The covers in the 'Gap closure: groups 1' section at the end of reg_file_sva.sv show that each of these situations is reached.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1888,4 +1888,60 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (threshold key and partial rule, register by register)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1j (gap group 1, key and partial
+         rule per register): no new assertion. The rules that see these faults
+         are already above - a_no_key_no_change and
+         a_write_rejected_matches_decision for the key (a write key waived for
+         one register, a write-back, or the disable key taken for it; a
+         rejection forced by the disable key), a_rejected_commit_changes_nothing
+         and a_write_rejected_matches_decision for the partial rule when byte 0
+         was not written, and a_off_only_registers for the S_OFF gate seen on
+         clean_run_target alone. What was missing was a transaction that
+         reaches them, and these covers state that each one is now driven:
+           - one threshold alone, keyless, at every register that can be
+             written alone, and the S_OFF-only registers written back keyless
+           - the host-disable key armed at a threshold commit, without and
+             with the write key
+           - hiccup_base or clean_run_target partly written without byte 0
+           - clean_run_target written without hiccup_base, changed outside
+             S_OFF, and hiccup_base last in a frame, accepted
+*/
+
+c_keyless_trip_run_alone:    cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && (dut_temp_dirty == 11'b000_0000_0001));
+c_keyless_max_strikes_alone: cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && (dut_temp_dirty == 11'b000_0000_0100));
+c_keyless_hiccup_alone:      cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && (dut_temp_dirty == 11'b000_0111_0000));
+c_keyless_clean_alone:       cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && (dut_temp_dirty == 11'b111_0000_0000));
+c_keyless_writeback:         cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && !dut_unlock_armed && chk_off_written
+                               && !chk_off_change && (dut_temp_dirty[3:0] == 4'b0000));
+c_commit_disable_key_only:   cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && dut_disable_armed && !dut_unlock_armed
+                               && (|dut_temp_dirty));
+c_commit_both_keys:          cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && dut_disable_armed && dut_unlock_armed
+                               && (|dut_temp_dirty) && !chk_reject);
+c_partial_hiccup_no_byte_0:  cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && dut_unlock_armed && chk_off_ok
+                               && !dut_temp_dirty[4] && (dut_temp_dirty[5] || dut_temp_dirty[6]));
+c_partial_clean_no_byte_0:   cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && dut_unlock_armed && chk_off_ok
+                               && !dut_temp_dirty[8] && (dut_temp_dirty[9] || dut_temp_dirty[10]));
+c_clean_alone_not_off:       cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && dut_unlock_armed && !chk_off_ok && chk_clean_all
+                               && !chk_hiccup_any && !dut_temp_dirty[7] && chk_off_change);
+c_hiccup_last_accepted:      cover property (@(posedge clk) disable iff (!rst_n)
+                               integrity_OK && dut_unlock_armed && chk_hiccup_all
+                               && !chk_clean_any && !dut_temp_dirty[7] && !chk_reject);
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
@@ -3435,2 +3435,288 @@
 
     await check_sva(dut, failures_before)
+
+
+# ------------------------------------------------------------------------------
+# AI-written tests, group 1 of the reg_file gap decisions (threshold staging and
+# commit, register by register): the write key, the partial rule and the S_OFF
+# gate each need a transaction that reaches ONE register, or ONE key, at a time.
+# A burst runs upward through the bank, so such a transaction is built by
+# letting the 7-bit address wrap: the bytes of interest come first, the write key
+# at 0x4F (and one more byte after it, so the key is strobed) comes last.
+# Added below the earlier group 1 tests.
+# ------------------------------------------------------------------------------
+
+def ai_span_frame(start, last, values):
+
+    """
+    Purpose: The data bytes of one write that starts at address start and runs,
+             with the 7-bit wrap, up to and including address last. The byte at
+             each address is values[address]; an address not in values gets 0x00,
+             which no register treats as a key or as a change.
+    """
+    length = ((last - start) & 0x7F) + 1
+    return [values.get((start + offset) & 0x7F, 0x00) for offset in range(length)]
+
+
+def ai_le_bytes(value, count):
+
+    """
+    Purpose: value as count bytes, low byte first - the order of the bank.
+    """
+    return [(value >> (8 * index)) & 0xFF for index in range(count)]
+
+
+def ai_bank_bytes(model, **changes):
+
+    """
+    Purpose: The eleven bank bytes 0x50-0x5A as read back from the model, with
+             the named registers replaced - what firmware writes after the key.
+    """
+    values = dict(model.thresholds)
+    values.update(changes)
+    data = []
+    for name, info in THRESHOLD_BIODATA.items():
+        data += ai_le_bytes(values[name], info["bytes"])
+    return data
+
+
+async def ai_threshold_row(dut, model, description, state, address, data, wanted):
+
+    """
+    Purpose: One row: set the supervisor state, write data from address, tell
+             the model, check that the model decided as the row expects, then
+             compare every register with the scoreboard.
+    """
+    dut._log.info(f"threshold row: {description}")
+    set_sup_state(dut, model, state)
+    await spi_write(dut, address, data)
+    reason = model.apply_write(address, data)
+    assert reason == wanted, f"{description}: model decided {reason}, the row expects {wanted}"
+    await scoreboard_check(dut, model)
+
+
+@cocotb.test()
+async def multibyte_partial_without_byte_0(dut):
+
+    """
+    Purpose: Closes gap group 1 (the partial rule for hiccup_base and
+             clean_run_target when byte 0 is NOT among the bytes written). The
+             write key is held and the state is S_OFF, so the only reason to
+             refuse is that a multi-byte register is partly written. Each frame
+             starts inside the register (0x55, 0x56 for hiccup_base; 0x59, 0x5A
+             for clean_run_target), so its low bytes are never written, and wraps
+             round to the write key 0x4F and trip_run. The model says "partial":
+             nothing commits, trip_run and the rest of the bank included. A
+             partial rule that is armed by byte 0 alone accepts, and
+             a_write_rejected_matches_decision (and a_rejected_commit_changes_nothing)
+             fail at the commit. The scoreboard compares every register after
+             each row.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # new_tail: cycles_per_step 40, clean_run_target 100000 (0xA0 0x86 0x01) -
+    #           all different from the defaults, so an acceptance is visible
+    new_tail = {0x57: 40, 0x58: 0xA0, 0x59: 0x86, 0x5A: 0x01}
+    # key_and_trip: the write key and, after it, trip_run changed to 5
+    key_and_trip = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_TRIP_RUN: 5}
+
+    # (description, start address, bytes written by address)
+    partial_cases = [
+        ("hiccup_base bytes 1-2, rest of the bank after them", 0x55,
+         {0x55: 0x11, 0x56: 0x22, **new_tail, **key_and_trip}),
+        ("hiccup_base byte 2, rest of the bank after it",      0x56,
+         {0x56: 0x22, **new_tail, **key_and_trip}),
+        ("clean_run_target bytes 1-2",                         0x59,
+         {0x59: 0x86, 0x5A: 0x01, **key_and_trip}),
+        ("clean_run_target byte 2",                            0x5A,
+         {0x5A: 0x01, **key_and_trip}),
+    ]
+
+    for description, start, values in partial_cases:
+        data = ai_span_frame(start, ADDR_TRIP_RUN, values)
+        await ai_threshold_row(dut, model, description, SUP_S_OFF, start, data, "partial")
+
+    assert model.thresholds == THRESHOLD_DEFAULTS, \
+        f"model thresholds {model.thresholds} moved from the defaults"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def keyless_threshold_writes(dut):
+
+    """
+    Purpose: Closes gap group 1 (the write key is needed whichever register
+             is the only one written). No frame here carries the key: each row
+             writes one register alone, in S_OFF, and the model says "no_key".
+             Per register two rows: a value that CHANGES the register (clamped
+             value different from the live one - max_strikes raw 1, not a
+             value that clamps back to 3) and its present value written back.
+             Then the S_OFF-only registers written back as they are, alone and
+             together, in S_OFF and in S_RUN, S_SS and S_HICCUP: a write-back
+             changes nothing, but it still needs the key, and write_rejected
+             must be set. A key requirement that is waived for one register
+             (trip_ss, max_strikes, max_on, cycles_per_step) or for a
+             write-back commits the write and clears write_rejected: a_no_key_no_change
+             or a_write_rejected_matches_decision fails at the commit.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    live = THRESHOLD_DEFAULTS
+    hiccup_live = ai_le_bytes(live["hiccup_base"], 3)
+    clean_live  = ai_le_bytes(live["clean_run_target"], 3)
+    big_bytes   = ai_le_bytes(100000, 3)
+
+    # (description, state, start address, data bytes)
+    keyless_cases = [
+        ("trip_run alone, changed",           SUP_S_OFF, 0x50, [5]),
+        ("trip_run alone, present value",     SUP_S_OFF, 0x50, [live["trip_run"]]),
+        ("trip_ss alone, changed",            SUP_S_OFF, 0x51, [10]),
+        ("trip_ss alone, present value",      SUP_S_OFF, 0x51, [live["trip_ss"]]),
+        ("max_strikes alone, changed",        SUP_S_OFF, 0x52, [1]),
+        ("max_strikes alone, present value",  SUP_S_OFF, 0x52, [live["max_strikes"]]),
+        ("max_on_limit alone, changed",       SUP_S_OFF, 0x53, [40]),
+        ("max_on_limit alone, present value", SUP_S_OFF, 0x53, [live["max_on_limit"]]),
+        ("hiccup_base alone, changed",        SUP_S_OFF, 0x54, big_bytes),
+        ("hiccup_base alone, present value",  SUP_S_OFF, 0x54, hiccup_live),
+        ("cycles_per_step alone, changed",    SUP_S_OFF, 0x57, [40]),
+        ("cycles_per_step alone, present value", SUP_S_OFF, 0x57, [live["cycles_per_step"]]),
+        ("clean_run_target alone, changed",   SUP_S_OFF, 0x58, big_bytes),
+        ("clean_run_target alone, present value", SUP_S_OFF, 0x58, clean_live),
+        ("S_OFF-only registers, all present values", SUP_S_OFF, 0x54,
+         hiccup_live + [live["cycles_per_step"]] + clean_live),
+    ]
+    for state in (SUP_S_RUN, SUP_S_SS, SUP_S_HICCUP):
+        keyless_cases += [
+            ("hiccup_base present value",     state, 0x54, hiccup_live),
+            ("cycles_per_step present value", state, 0x57, [live["cycles_per_step"]]),
+            ("clean_run_target present value", state, 0x58, clean_live),
+            ("S_OFF-only registers, all present values", state, 0x54,
+             hiccup_live + [live["cycles_per_step"]] + clean_live),
+        ]
+
+    for description, state, address, data in keyless_cases:
+        await ai_threshold_row(dut, model, f"{description} (state {state})", state,
+                               address, data, "no_key")
+
+    assert model.thresholds == THRESHOLD_DEFAULTS, \
+        f"model thresholds {model.thresholds} moved from the defaults"
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def threshold_commit_with_disable_key_armed(dut):
+
+    """
+    Purpose: Closes gap group 1 (the host-disable key and the threshold key are
+             two different things). The disable key at 0x40 is released by the
+             next write to CONTROL, so a threshold transaction can hold it at its
+             commit only if it ENDS on 0x40. Both frames are therefore wrapped:
+               - from trip_run (0x50) on, the bank, then zeros round to 0x40 =
+                 the disable key: no write key was written, so the model says
+                 "no_key". A threshold check that takes the armed disable key
+                 as the write key commits the bank and clears write_rejected;
+                 a_no_key_no_change and a_write_rejected_matches_decision fail
+               - from the write key 0x4F on, the bank, then zeros round to 0x40
+                 = the disable key: both keys are armed at the commit, and the
+                 model says "accepted". A check that refuses while the disable
+                 key is armed sets write_rejected and leaves the bank:
+                 a_write_rejected_matches_decision and the scoreboard fail
+             The no-key frame runs again after the accepted one, with other
+             values, so the live bank differs from the written one both times.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    def bank_values(trip_run, trip_ss, strikes, max_on, hiccup, cycles, clean):
+        data = [trip_run, trip_ss, strikes, max_on] + ai_le_bytes(hiccup, 3) + [cycles] + ai_le_bytes(clean, 3)
+        return {ADDR_TRIP_RUN + index: byte for index, byte in enumerate(data)}
+
+    first_bank  = bank_values(5, 10, 1, 40, 100000, 40, 100000)
+    second_bank = bank_values(7, 11, 2, 50, 150000, 20, 200000)
+
+    disable_only = {ADDR_DISABLE_KEY: DISABLE_KEY}
+    both_keys    = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_DISABLE_KEY: DISABLE_KEY}
+
+    rows = [
+        ("bank, then disable key, no write key",   ADDR_TRIP_RUN,  {**first_bank, **disable_only},   "no_key"),
+        ("write key, bank, then disable key",      ADDR_WRITE_KEY, {**first_bank, **both_keys},      "accepted"),
+        ("bank, then disable key, no write key, other values",
+                                                   ADDR_TRIP_RUN,  {**second_bank, **disable_only},  "no_key"),
+    ]
+
+    for description, start, values, wanted in rows:
+        data = ai_span_frame(start, ADDR_DISABLE_KEY, values)
+        await ai_threshold_row(dut, model, description, SUP_S_OFF, start, data, wanted)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def clean_run_alone_and_cut_frames(dut):
+
+    """
+    Purpose: Closes gap group 1 (the S_OFF gate and the partial rule see
+             clean_run_target and hiccup_base on their own). Rows, with the
+             write key held in each:
+               - clean_run_target written WITHOUT hiccup_base (the frame starts
+                 at 0x58 and wraps to the key and trip_run): changed outside
+                 S_OFF it must be refused ("not_off"), written back it is
+                 accepted, changed in S_OFF it is accepted. A gate that tests
+                 clean_run_target only when hiccup_base was written too accepts the
+                 change outside S_OFF; a_off_only_registers and
+                 a_write_rejected_matches_decision fail
+               - hiccup_base last in the frame (the frame is cut after its
+                 third byte, or after cycles_per_step), changed in S_OFF and
+                 written back outside S_OFF: both are accepted. A partial rule
+                 or gate that looks at clean_run_target whenever hiccup_base is
+                 written refuses them, and write_rejected comes out wrong.
+             The values are taken from the model's live bank at each row.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    def clean_only(change):
+        # the three clean_run_target bytes, then the write key and trip_run
+        clean_value = model.thresholds["clean_run_target"] + change
+        values = {ADDR_WRITE_KEY: WRITE_KEY, ADDR_TRIP_RUN: model.thresholds["trip_run"]}
+        for index, byte in enumerate(ai_le_bytes(clean_value, 3)):
+            values[0x58 + index] = byte
+        return ai_span_frame(0x58, ADDR_TRIP_RUN, values)
+
+    def cut_frame(length, **changes):
+        # the write key and the first length bank bytes
+        return [WRITE_KEY] + ai_bank_bytes(model, **changes)[:length]
+
+    hiccup_end = 7      # trip_run .. max_on, then the three hiccup_base bytes
+    cycles_end = 8      # ... and cycles_per_step
+
+    # (description, state, start address, frame, verdict)
+    rows = [
+        ("running, clean_run_target changed, no hiccup_base",
+         SUP_S_RUN, 0x58, lambda: clean_only(1),            "not_off"),
+        ("running, clean_run_target written back, no hiccup_base",
+         SUP_S_RUN, 0x58, lambda: clean_only(0),            "writeback"),
+        ("off, clean_run_target changed, no hiccup_base",
+         SUP_S_OFF, 0x58, lambda: clean_only(50000),        "accepted"),
+        ("off, hiccup_base changed, frame cut after it",
+         SUP_S_OFF, ADDR_WRITE_KEY,
+         lambda: cut_frame(hiccup_end, hiccup_base=150000), "accepted"),
+        ("off, hiccup_base and cycles_per_step changed, frame cut after cycles_per_step",
+         SUP_S_OFF, ADDR_WRITE_KEY,
+         lambda: cut_frame(cycles_end, hiccup_base=200000, cycles_per_step=20), "accepted"),
+        ("running, hiccup_base written back, frame cut after it, trip_run changed",
+         SUP_S_RUN, ADDR_WRITE_KEY,
+         lambda: cut_frame(hiccup_end, trip_run=7),         "writeback"),
+        ("running, cycles_per_step written back, frame cut after it, trip_run changed",
+         SUP_S_RUN, ADDR_WRITE_KEY,
+         lambda: cut_frame(cycles_end, trip_run=6),         "writeback"),
+    ]
+
+    for description, state, start, frame, wanted in rows:
+        await ai_threshold_row(dut, model, description, state, start, frame(), wanted)
+
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was simulated, so every claim here is untested. Nothing existing was changed. The checker gets a new closure section with covers only, and the test file gets four new tests plus four helpers appended at the end under the existing AI header. Points to check at the run. First, the wrapped frames are 113 to 124 data bytes, which is 126 bytes on the wire at most. I assumed spi_slave has no byte counter that overflows below 128 and that the arm timer (65,536 clocks) outlasts the ~114-byte frame that holds the write key from its first byte. The latter is about 45,000 clocks. If a frame is aborted, the 'model decided' asserts or the scoreboard will say so. Second, the new covers must be hit for the run to be accepted. Third, the earlier single_register_writes test already drove several of these keyless writes, yet the mutants survived. Either that test was added after the mutation run, or the mutants need a stronger stimulus, such as the changing max_strikes value I now use. If 104, 325, 358 or 359 still survive after promotion, the RTL expression for them needs to be looked at. I cannot read it."

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 20 turns, 1148474 in / 45445 out, $1.056

Testbench on the real RTL with the new checkers: survived, 130 SVA covers hit.
