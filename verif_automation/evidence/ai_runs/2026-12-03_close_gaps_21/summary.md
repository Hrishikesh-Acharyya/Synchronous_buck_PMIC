# Gap closure for `spi_slave` - 2026-12-03 - commit d6c1ad1

Scratch run: `2026-12-03_205337_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | spi_slave.170.CSK.1, spi_slave.172.SDL.1, spi_slave.172.CST.1, spi_slave.680.CSK.1, spi_slave.680.BDL.1, spi_slave.682.SDL.1, spi_slave.682.CST.1 | checker_and_stimulus | a_input_regs_reset_values, c_reset_after_sck_high, c_reset_after_cs_low, c_reset_after_idle_count |

- group 1: All seven mutants hit the reset branches of two spi_slave blocks: the sck_d/cs_n_d copies (line 170-172) and the idle counter (line 680-682). The bind already wires dut_sck_d, dut_cs_n_d and dut_idle_counter into the checker, but no check used them. New checker a_input_regs_reset_values asserts, while rst_n is low and with no disable iff, that sck_d is 0, cs_n_d is 1 and idle_counter is 0. This sees the following mutants. Reset never taken (the 170 and 680 CSK mutants): the registers keep their stale values. Dropped assignment (the 172 and 682 SDL mutants, and the 680 BDL mutant, whose empty body drops idle_counter along with the other assignment): the stale value is held through reset. Wrong constant (the 172 and 682 CST mutants): sck_d reads 1 or idle_counter reads 1 in reset. The existing tests already reset with the idle counter at about 70 (reset_restarts_idle_timeout), so they feed the idle_counter half of the check. Nothing reset with SCK high, so sck_d was 0 either way. New test reset_with_sck_high holds SCK high for 30 clocks with CS_n low (inside the 100-clock timeout), so sck_d is 1 and idle_counter is non-zero, then pulls rst_n with SCK falling. It releases reset with CS_n low and checks S_CMD and exactly one abort. The three covers show that resets really interrupted a bus with sck_d high, with CS low, and with the idle counter non-zero.

## Checker additions

```diff
--- a/sva/telemetry/spi_slave_sva.sv
+++ b/sva/telemetry/spi_slave_sva.sv
@@ -1093,4 +1093,48 @@
 */
 
+// Gap closure: groups 1 of the spi_slave gap decisions
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 11 (closes gap group 1):
+         The reset values of spi_slave's three input-side registers, which
+         group 1 does not see because none of them reaches a port at once.
+           - dut_sck_d is 0 and dut_cs_n_d is 1 in reset: the idle Mode 0 bus.
+             A stale sck_d of 1 would fake a falling SCK edge on the first
+             clock after release, and a stale cs_n_d of 0 a CS rise.
+           - dut_idle_counter is 0 in reset, so the SCK-idle timeout restarts
+             from nothing when a reset is released with CS low.
+         No disable iff - reset is the condition under test. The covers show
+         the checks were made after a reset that really interrupted a bus
+         with SCK high, with CS low, and with the idle counter part-way up,
+         the three histories on which a missing or wrong reset value shows.
+*/
+
+property p_input_regs_reset_values;
+
+  @(posedge clk)
+    (!rst_n) |-> (!dut_sck_d && dut_cs_n_d && (dut_idle_counter == '0));
+
+endproperty
+
+a_input_regs_reset_values: assert property (p_input_regs_reset_values)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+      "a_input_regs_reset_values: in reset sck_d=%0b cs_n_d=%0b idle_counter=%0d",
+      dut_sck_d, dut_cs_n_d, dut_idle_counter));
+
+  end
+
+c_reset_after_sck_high:  cover property (@(posedge clk)
+                             (!rst_n) && $past(rst_n) && $past(dut_sck_d));
+c_reset_after_cs_low:    cover property (@(posedge clk)
+                             (!rst_n) && $past(rst_n) && !$past(dut_cs_n_d));
+c_reset_after_idle_count: cover property (@(posedge clk)
+                             (!rst_n) && $past(rst_n) && ($past(dut_idle_counter) != '0));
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
@@ -1602,2 +1602,39 @@
 
     await check_sva(dut, failures_before)
+
+
+@cocotb.test()
+async def reset_with_sck_high(dut):
+
+    """
+    Purpose: Closes gap group 1 for the reset values of spi_slave's input-side
+             registers (the one-clock copies of SCK and CS_n, and the SCK-idle
+             counter). Every earlier reset left SCK low, so sck_d held 0
+             either way and a reset branch that drops sck_d or sets it to 1
+             could not be told from the right one. Here CS_n is low and SCK
+             is raised and held for 30 clocks (inside the 100-clock timeout),
+             long enough to pass the input filter, so sck_d is 1 and the idle
+             counter is part-way up when rst_n is pulled; SCK falls with the
+             reset, as on a real master that is reset as well. While rst_n is
+             low a_input_regs_reset_values sees sck_d, cs_n_d and idle_counter
+             at their reset values; a register that kept its old value, or
+             took the wrong one, fails it. The reset is released with CS_n
+             still low: spi_slave must see a fresh CS fall (S_CMD) and the
+             later CS_n rise must abort exactly once, as in the earlier tests
+             of this group.
+    """
+    failures_before = await start_test(dut)
+
+    await ai_open_frame(dut)
+    dut.MOSI.value = 0
+    await Timer(SCK_HALF_PERIOD_NS, units="ns")
+    dut.SCK.value = 1
+    await ClockCycles(dut.clk, 30)
+    await FallingEdge(dut.clk)
+    sck_d_before = int(dut.u_spi_slave.sck_d.value)
+    assert sck_d_before == 1, f"SCK held high for 30 clocks, but sck_d = {sck_d_before}, expected 1"
+
+    await ai_reset_cycle(dut, "reset with SCK held high")
+    await ai_cs_low_aftermath(dut, "reset with SCK held high")
+
+    await check_sva(dut, failures_before)
```

Agent's note: I wrote both files but could not run anything, so none of it is built or simulated. The mutants are killed only if the simulator says so.

Risks to check in the gate:
- The gate looks for exactly one 'Gap closure' comment line. The checker already had one for group 3, and I added a second, `// Gap closure: groups 1 of the spi_slave gap decisions`, for group 1. If the gate wants a single line, merge them in the designer's review.
- The AI-section title in the testbench still reads 'groups 1, 2, 3, 4'. I left it unchanged to keep the insertion-only rule. The new test is appended below the existing AI tests.
- I retyped both files in full, because I had no way to copy them. If any existing line differs from the original (trailing whitespace, for example), the insertion-only gate will flag it. A diff against ref/ will show it.
- The new test reads `dut.u_spi_slave.sck_d` from cocotb. That name comes from bind_sva.sv. If the wrapper does not expose it, drop that one assertion. The checker does not depend on it.
- The reset-value assertion could in principle fail on the very first clock at time zero, if the simulator randomises initial values. a_outputs_idle_in_reset has the same exposure.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 13 turns, 564893 in / 57923 out, $1.133

Testbench on the real RTL with the new checkers: survived, 74 SVA covers hit.

## Designer edit before the run

The designer bound three internals into the checker before this run (bind_sva.sv: dut_sck_d, dut_cs_n_d, dut_idle_counter; three new checker ports), as for strike_counter, so the reset values of the input copies and the SCK-idle count can be checked.
