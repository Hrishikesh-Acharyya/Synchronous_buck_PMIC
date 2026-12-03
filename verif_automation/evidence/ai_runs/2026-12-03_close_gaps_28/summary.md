# Gap closure for `reg_file` - 2026-12-03 - commit 6ef3806

Scratch run: `2026-12-03_223431_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.260.AIM.316, reg_file.569.AIM.270, reg_file.569.AIM.38, reg_file.569.AIM.93, reg_file.569.SIB.3, reg_file.569.SIB.4, reg_file.570.AIM.24, reg_file.570.AIM.269, reg_file.570.CID.1, reg_file.570.CIS.1 | checker_and_stimulus | a_key_readbacks, c_key_disable_addr_unlock_armed, c_key_write_addr_unlock_armed, a_control_bits_by_source, c_control_unlock_only, c_control_scratch_only, c_control_disable_pending_hi, c_control_enable_pending_lo |

- group 1: Checker: a_key_readbacks requires rdata == {7'b0, disable_armed} at addr 0x40 and {7'b0, unlock_armed} at 0x4F on every clock. This catches the swapped flags (AIM.24, CIS.1) and the missing 0x4F case (CID.1). a_control_bits_by_source names the CONTROL bit sources (bit 1 = disable_armed, bit 2 = en_pending, bit 0 = live spi_enable). It fails for AIM.270, SIB.4, SIB.3, AIM.93 and AIM.38 once the stimulus makes the wrong source differ from the right one. Stimulus: the new test key_and_control_flags_third_pass uses long writes that wrap the 7-bit address back onto 0x40, 0x41 and 0x4F while a flag is set. The four writes are: write key armed (129 bytes), SCRATCH pending at 0x41, disable pending with spi_enable still 1, and enable pending with spi_enable 0. The new test fault_clear_alone_at_each_speed reads 0x20 alone at every SCK speed, after a one-byte STATUS read, and counts the pulses. a_fault_clear_exact and a_fault_clear_on_first_byte were already in the checker for AIM.316. The existing 0x20-alone reads already drive that stimulus, so these are extra variants and I cannot say why that mutant survived. Not closable: AIM.269 (WRITE_KEY readback also set when only the host disable is armed). disable_armed cannot be high while the address is 0x4F, because any path from 0x40 to 0x4F passes a CONTROL write, and that write always releases it. The mutant is unobservable from the ports, so no stimulus can kill it.

## Checker additions

```diff
--- a/sva/telemetry/reg_file_sva.sv
+++ b/sva/telemetry/reg_file_sva.sv
@@ -1222,4 +1222,92 @@
 */
 
+// Gap closure: groups 1 of the reg_file gap decisions (third pass: key readbacks, CONTROL with the other flag set)
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1g (gap group 1, key registers):
+         The two key registers read back {7'b0, armed} at every clock the
+         address names them: 0x40 shows disable_armed alone, 0x4F shows
+         unlock_armed alone. Neither key survives into a read transaction, so
+         the flags are non-zero only while a long write passes the address;
+         the covers need the write key armed at both addresses, so a swap of
+         the two flags, a missing 0x4F case or a mix of the two keys shows.
+         (disable_armed cannot be armed while the address is 0x4F or 0x40: the
+         write to CONTROL, which lies between, always releases it.)
+*/
+
+property p_key_readbacks;
+
+  @(posedge clk) disable iff (!rst_n)
+    ((addr != ADDR_DISABLE_KEY) || (rdata == {7'b0, dut_disable_armed}))
+ && ((addr != ADDR_WRITE_KEY)   || (rdata == {7'b0, dut_unlock_armed}));
+
+endproperty
+
+a_key_readbacks: assert property (p_key_readbacks)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_key_readbacks: addr %0h read %0h with disable_armed=%0b unlock_armed=%0b",
+      addr, rdata, dut_disable_armed, dut_unlock_armed));
+
+  end
+
+c_key_disable_addr_unlock_armed: cover property (@(posedge clk) disable iff (!rst_n)
+                                   (addr == ADDR_DISABLE_KEY) && dut_unlock_armed && !dut_disable_armed);
+c_key_write_addr_unlock_armed:   cover property (@(posedge clk) disable iff (!rst_n)
+                                   (addr == ADDR_WRITE_KEY) && dut_unlock_armed);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 1h (gap group 1, CONTROL, other flags):
+         a_control_flag_bits already compares all four bits; this group names
+         the situations where the wrong source for a bit differs from the
+         right one, and has the covers that are only hit when they are driven:
+           - the write key armed and the disable key not (bit 1 must not
+             follow unlock_armed)
+           - a SCRATCH write pending and no CONTROL change (bit 2 must not
+             follow scratch_pending)
+           - a disable pending while spi_enable is still high (bit 0 must be
+             the live level, not the pending value)
+           - an enable pending while spi_enable is still low (the same, the
+             other way round)
+*/
+
+property p_control_bits_by_source;
+
+  @(posedge clk) disable iff (!rst_n)
+    (addr == ADDR_CONTROL)
+        |-> ((rdata[1] == dut_disable_armed)
+          && (rdata[2] == dut_en_pending)
+          && (rdata[0] == spi_enable));
+
+endproperty
+
+a_control_bits_by_source: assert property (p_control_bits_by_source)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_control_bits_by_source: CONTROL read %0h with disable_armed=%0b unlock_armed=%0b en_pending=%0b/%0b scratch_pending=%0b spi_enable=%0b",
+      rdata, dut_disable_armed, dut_unlock_armed, dut_en_pending, dut_en_pending_val,
+      dut_scratch_pending, spi_enable));
+
+  end
+
+c_control_unlock_only:         cover property (@(posedge clk) disable iff (!rst_n)
+                                 (addr == ADDR_CONTROL) && dut_unlock_armed && !dut_disable_armed);
+c_control_scratch_only:        cover property (@(posedge clk) disable iff (!rst_n)
+                                 (addr == ADDR_CONTROL) && dut_scratch_pending && !dut_en_pending);
+c_control_disable_pending_hi:  cover property (@(posedge clk) disable iff (!rst_n)
+                                 (addr == ADDR_CONTROL) && dut_en_pending && !dut_en_pending_val && spi_enable);
+c_control_enable_pending_lo:   cover property (@(posedge clk) disable iff (!rst_n)
+                                 (addr == ADDR_CONTROL) && dut_en_pending && dut_en_pending_val && !spi_enable);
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
@@ -1923,2 +1923,84 @@
 
     await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def key_and_control_flags_third_pass(dut):
+
+    """
+    Purpose: Closes gap group 1 (key register readbacks, CONTROL with the
+             other flag set). Reads show no armed key and no pending change,
+             so the address is walked past 0x40, 0x41 and 0x4F inside long
+             writes, where the read mux (a function of the address alone) puts
+             those registers on rdata with a flag set:
+               - from the write key, 129 bytes: the key stays armed while the
+                 address wraps past 0x40 (key register, disable not armed),
+                 0x41 (CONTROL bit 1 must stay 0 with only the write key
+                 armed) and back to 0x4F (key register reads 1). The writes
+                 on the way are legal: the bank takes zeros, clamped
+               - from SCRATCH, 64 bytes: a SCRATCH write is pending, no CONTROL
+                 change, when the address reaches 0x41 (bit 2 must stay 0)
+               - from the disable key with a disable, then 128 more bytes: the
+                 disable is pending while spi_enable is still 1 when the
+                 address wraps back to 0x41 (bit 0 must be the live 1)
+               - from CONTROL = enable, 129 bytes, now that the disable has
+                 committed: the enable is pending while spi_enable is 0 at
+                 0x41 (bit 0 must be the live 0)
+             a_key_readbacks and a_control_bits_by_source see each one on the
+             clock the address is there. The model decides the outcome of every
+             write and the scoreboard compares every register after each.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    # (description, start address, data bytes)
+    long_writes = [
+        ("write key armed past 0x40, 0x41 and 0x4F", ADDR_WRITE_KEY,
+                                                     [WRITE_KEY] + [0x00] * 127 + [WRITE_KEY]),
+        ("SCRATCH pending, address at CONTROL",      ADDR_SCRATCH,     [0x5A] + [0x00] * 63),
+        ("disable pending, address at CONTROL",      ADDR_DISABLE_KEY, [DISABLE_KEY, 0x00] + [0x00] * 128),
+        ("enable pending while disabled",            ADDR_CONTROL,     [0x01] + [0x00] * 128),
+    ]
+
+    for description, address, data in long_writes:
+        dut._log.info(f"key and control flags: {description}")
+        await spi_write(dut, address, data)
+        model.apply_write(address, data)
+        await scoreboard_check(dut, model)
+
+    await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def fault_clear_alone_at_each_speed(dut):
+
+    """
+    Purpose: Closes gap group 1 (a one-byte read of 0x20). The fault record
+             must clear when 0x20 is the only byte of a read, at every SCK
+             speed the random walk uses and right after a one-byte read of
+             another address. Each read must give exactly one
+             fault_reg_read_done pulse; a_fault_clear_exact and
+             a_fault_clear_on_first_byte see it at the port.
+    """
+    failures_before = await start_test(dut)
+    model = RegfileModel()
+
+    pulse_count = [0]      # a one-item list, so the watcher below can update it
+
+    async def count_clear_pulses():
+        while True:
+            await RisingEdge(dut.fault_reg_read_done)
+            pulse_count[0] = pulse_count[0] + 1
+
+    cocotb.start_soon(count_clear_pulses())
+
+    for half_period_ns in SCK_HALF_PERIODS:
+        await spi_read(dut, ADDR_STATUS, 1, half_period_ns=half_period_ns)
+        before = pulse_count[0]
+        await spi_read(dut, ADDR_FTIME_2, 1, half_period_ns=half_period_ns)
+        await ClockCycles(dut.clk, IDLE_CLKS)
+        seen = pulse_count[0] - before
+        assert seen == 1, f"0x20 alone at SCK half period {half_period_ns} ns: {seen} clear pulse(s), expected 1"
+
+    await scoreboard_check(dut, model)
+    await check_sva(dut, failures_before)
```

Agent's note: Nothing was compiled or simulated here, so none of this has run. Additions only: out/sva/reg_file_sva.sv has a third closure section (groups 1g and 1h), and out/tb_additions/test_host_if.py has two tests appended under the existing AI header. The 129 and 130-byte frames take about 1.05 ms at SCK 500 ns, against the arm timer's 2^16 clocks (about 1.31 ms). If the write key lapses mid-frame, c_key_write_addr_unlock_armed will not be hit and the gate will say so. The new tests assume the scoreboard and RegfileModel handle wrapped writes the same way they did for the earlier 128-byte tests. AIM.269 is the one unclosable mutant, for the reason in the group entry. It may be an equivalent mutant at the port level, so the designer could consider marking it equivalent. No RTL change requested.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 18 turns, 735246 in / 18643 out, $0.603

Testbench on the real RTL with the new checkers: survived, 91 SVA covers hit.
