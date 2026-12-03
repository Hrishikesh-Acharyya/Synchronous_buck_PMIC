# Gap closure for `pmic_top` - 2026-12-03 - commit 6acf53d

Scratch run: `2026-12-03_214831_close_gaps`. Models: claude-sonnet-5-5. Gate: **passed**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.97.CST.1, pmic_top.165.CST.1 | stimulus_added | Phase 21 checks (reset released with inputs away from reset values) |
| 2 | pmic_top.159.AIM.289, pmic_top.162.AIM.238, pmic_top.162.AIM.347, pmic_top.162.AIM.348, pmic_top.165.AIM.290, pmic_top.350.AIM.138, pmic_top.354.AIM.213, pmic_top.355.AIM.137 | stimulus_added | CS_n filter: clocks to see a select equal clocks to see a deselect, CS_n low glitch of 6 clocks (filter 8): filtered CS_n stays high (bad clocks), CS_n low glitch of 6 clocks (filter 8): slave stays in S_IDLE (bad clocks), SCK filter: clocks to see a rising edge equal clocks to see a falling edge, MOSI filter: set-up clocks for a rising bit equal those for a falling bit, SCK low glitch of 6 clocks while high (filter 8): read data unaffected, CS_n high glitch of 6 clocks in a read: MISO keeps the data bit, CS_n high glitch of 6 clocks in a read: read enable stays on, CS_n high glitch of 6 clocks in a read: slave stays in S_READ, CS_n high glitch of 6 clocks in a read: read data unaffected |

- group 1: Unchanged from the previous attempt. Phase 21 releases reset with each input in its opposite state and checks the first clocks after release, so a wrong synchroniser or filter reset value shows as a FAIL. I did not re-read this phase in this pass.

- group 2: Phase 22 puts the SPI edges on the clock and counts, in clocks, how long each filter takes to see a rise against a fall. It also puts glitches of 6 clocks, shorter than the 8-clock filter, on CS_n and on the SCK falling edge. A skewed or bypassed filter then changes a count or the read data, and a check FAILs. This pass only fixed the build error from the earlier refusal. The task argument `dist` is a SystemVerilog keyword, and Verilator rejected it. I renamed it to `skew_clks` in `spi_read_lsb_skew` (its declaration, the Purpose comment and the `repeat`). The other errors in the build log came after that one and should go with it. I could not run the build, so I have not confirmed this.

## Testbench additions - need `APPROVE_EDITS=1` to promote

```diff
--- a/tb/pmic_top_tb.v
+++ b/tb/pmic_top_tb.v
@@ -80,4 +80,6 @@
 #                     19 programmed thresholds reach the protection (telemetry)
 #                     20 SPI corners: read-only, unmapped, wrap, glitches
+#                     21 reset released with every input away from its reset value
+#                     22 SPI input filters at clock level: CS_n, SCK, MOSI timing, glitches
 #
 #                   Internal probes. Stimulus enters through pins only. The
@@ -3432,4 +3434,298 @@
 endtask
 
+task spi_cs_filter_probe;
+
+    /*
+    Purpose:
+    ---
+    Phase 22, chip select: the filtered CS_n takes as many clocks to see a select
+    as a deselect (edges placed on a clock, so the count is exact), and a 6-clock
+    CS_n pulse - shorter than the 8-clock filter, longer than half of it - moves
+    neither the filtered CS_n nor the slave out of S_IDLE.
+    */
+
+    integer k_i;
+    integer d_fall;
+    integer d_rise;
+    integer low_clks;
+    integer bad_state;
+    begin
+
+        d_fall    = 0;
+        d_rise    = 0;
+        low_clks  = 0;
+        bad_state = 0;
+        CS_n = 1'b1;
+        #(30.0 * CLK_PERIOD_NS);
+        @(posedge clk);
+        #1;
+        CS_n = 1'b0;
+        for (k_i = 1; k_i <= 40; k_i = k_i + 1) begin
+
+            @(posedge clk);
+            #1;
+            if ((d_fall == 0) && (cs_filt_int === 1'b0)) d_fall = k_i;
+
+        end
+        CS_n = 1'b1;
+        for (k_i = 1; k_i <= 40; k_i = k_i + 1) begin
+
+            @(posedge clk);
+            #1;
+            if ((d_rise == 0) && (cs_filt_int === 1'b1)) d_rise = k_i;
+
+        end
+        check("CS_n filter: select and deselect both reach the filtered CS_n", (d_fall != 0) && (d_rise != 0));
+        check_eq("CS_n filter: clocks to see a select equal clocks to see a deselect", d_fall, d_rise);
+        #(30.0 * CLK_PERIOD_NS);
+        @(posedge clk);
+        #1;
+        CS_n = 1'b0;
+        for (k_i = 1; k_i <= 6; k_i = k_i + 1) begin
+
+            @(posedge clk);
+            #1;
+            if (cs_filt_int !== 1'b1) low_clks = low_clks + 1;
+            if (spi_state_int !== SPI_IDLE) bad_state = bad_state + 1;
+
+        end
+        CS_n = 1'b1;
+        for (k_i = 1; k_i <= 30; k_i = k_i + 1) begin
+
+            @(posedge clk);
+            #1;
+            if (cs_filt_int !== 1'b1) low_clks = low_clks + 1;
+            if (spi_state_int !== SPI_IDLE) bad_state = bad_state + 1;
+
+        end
+        check_eq("CS_n low glitch of 6 clocks (filter 8): filtered CS_n stays high (bad clocks)", low_clks, 0);
+        check_eq("CS_n low glitch of 6 clocks (filter 8): slave stays in S_IDLE (bad clocks)", bad_state, 0);
+
+    end
+
+endtask
+
+task spi_read_sck_timing(input [6:0] addr);
+
+    /*
+    Purpose:
+    ---
+    Phase 22, SCK: a one-byte read whose first command bit is clocked by an SCK
+    pulse placed on the clock, so the clocks the delayed filtered SCK takes to rise
+    and to fall can be counted. They must be equal; the rest of the frame is an
+    ordinary read.
+    */
+
+    integer k_i;
+    integer d_up;
+    integer d_dn;
+    reg [7:0] turnaround;
+    begin
+
+        d_up = 0;
+        d_dn = 0;
+        CS_n = 1'b0;
+        MOSI = 1'b1;
+        #(SPI_HALF_NS);
+        @(posedge clk);
+        #1;
+        SCK = 1'b1;
+        for (k_i = 1; k_i <= 40; k_i = k_i + 1) begin
+
+            @(posedge clk);
+            #1;
+            if ((d_up == 0) && (sck_d_int === 1'b1)) d_up = k_i;
+
+        end
+        SCK = 1'b0;
+        for (k_i = 1; k_i <= 40; k_i = k_i + 1) begin
+
+            @(posedge clk);
+            #1;
+            if ((d_dn == 0) && (sck_d_int === 1'b0)) d_dn = k_i;
+
+        end
+        #(SPI_HALF_NS);
+        spi_send_bits({addr, 1'b0}, 7);
+        spi_recv_byte(turnaround, 1'b0);
+        reads_issued = reads_issued + 1;
+        spi_recv_byte(rd_val, 1'b1);
+        #(SPI_HALF_NS) CS_n = 1'b1;
+        #(SPI_GAP_NS);
+        check("SCK filter: the rising and the falling edge both reach the delayed filtered SCK", (d_up != 0) && (d_dn != 0));
+        check_eq("SCK filter: clocks to see a rising edge equal clocks to see a falling edge", d_up, d_dn);
+
+    end
+
+endtask
+
+task spi_read_lsb_skew(input [6:0] addr, input integer skew_clks);
+
+    /*
+    Purpose:
+    ---
+    Phase 22, MOSI against SCK: a read whose last command bit (address bit 0)
+    changes skew_clks clocks before the SCK edge that samples it. The earlier bits and
+    the rest of the frame are ordinary. The register read back tells which value
+    of the bit the slave sampled.
+    */
+
+    reg [7:0] turnaround;
+    begin
+
+        CS_n = 1'b0;
+        #(SPI_HALF_NS);
+        spi_send_bits({1'b1, addr}, 7);
+        #(SPI_HALF_NS);
+        @(posedge clk);
+        #1;
+        MOSI = addr[0];
+        repeat (skew_clks) @(posedge clk);
+        #1;
+        SCK = 1'b1;
+        #(SPI_HALF_NS) SCK = 1'b0;
+        spi_recv_byte(turnaround, 1'b0);
+        reads_issued = reads_issued + 1;
+        spi_recv_byte(rd_val, 1'b0);
+        #(SPI_HALF_NS) CS_n = 1'b1;
+        #(SPI_GAP_NS);
+
+    end
+
+endtask
+
+task spi_read_sck_fall_glitch(input [6:0] addr);
+
+    /*
+    Purpose:
+    ---
+    Phase 22, SCK falling edge: a one-byte read in which SCK, high after the
+    sampling edge of the first data bit, drops for 6 clocks - shorter than the
+    filter - and returns. A filtered falling edge ignores it; one taken from the
+    unfiltered SCK shifts the read data early.
+    */
+
+    integer bit_idx;
+    reg [7:0] turnaround;
+    begin
+
+        CS_n = 1'b0;
+        #(SPI_HALF_NS);
+        spi_send_byte({1'b1, addr});
+        spi_recv_byte(turnaround, 1'b0);
+        reads_issued = reads_issued + 1;
+        MOSI = 1'b0;
+        #(SPI_HALF_NS) SCK = 1'b1;
+        rd_val[7] = MISO;
+        #(0.75 * SPI_HALF_NS);
+        SCK = 1'b0;
+        #(6.0 * CLK_PERIOD_NS);
+        SCK = 1'b1;
+        #(0.75 * SPI_HALF_NS);
+        SCK = 1'b0;
+        for (bit_idx = 6; bit_idx >= 0; bit_idx = bit_idx - 1) begin
+
+            #(SPI_HALF_NS) SCK = 1'b1;
+            rd_val[bit_idx] = MISO;
+            #(SPI_HALF_NS) SCK = 1'b0;
+
+        end
+        #(SPI_HALF_NS) CS_n = 1'b1;
+        #(SPI_GAP_NS);
+
+    end
+
+endtask
+
+task spi_read_cs_glitch(input [6:0] addr, output miso_in_glitch, output oe_in_glitch, output [2:0] state_in_glitch);
+
+    /*
+    Purpose:
+    ---
+    Phase 22, MISO against CS_n: a one-byte read in which CS_n goes high for 6
+    clocks - shorter than the filter - once the first data bit is on MISO, then
+    returns low. MISO, the read enable and the slave state are sampled while the
+    glitch is still high and the synchronised CS_n has long followed it: the read
+    must carry on, because the slave follows the filtered chip select.
+    */
+
+    reg [7:0] turnaround;
+    begin
+
+        CS_n = 1'b0;
+        #(SPI_HALF_NS);
+        spi_send_byte({1'b1, addr});
+        spi_recv_byte(turnaround, 1'b0);
+        reads_issued = reads_issued + 1;
+        #(0.75 * SPI_HALF_NS);
+        CS_n = 1'b1;
+        #(5.5 * CLK_PERIOD_NS);
+        miso_in_glitch  = MISO;
+        oe_in_glitch    = sdio_oe_int;
+        state_in_glitch = spi_state_int;
+        #(0.5 * CLK_PERIOD_NS);
+        CS_n = 1'b0;
+        spi_recv_byte(rd_val, 1'b0);
+        #(SPI_HALF_NS) CS_n = 1'b1;
+        #(SPI_GAP_NS);
+
+    end
+
+endtask
+
+task phase_spi_filter_timing;
+
+    /*
+    Purpose:
+    ---
+    Phase 22 (telemetry build): the three SPI input filters at clock level. The
+    master's edges elsewhere are many clocks apart, so a one-clock skew between the
+    filters, or one edge bypassing its filter, shows nowhere else. Here the filtered
+    CS_n and SCK are timed to the clock for a rise against a fall, the MOSI filter
+    is timed against SCK by finding the shortest set-up at which a rising and a
+    falling data bit are each sampled (the two must agree), and glitches shorter
+    than the filter are put on CS_n and on SCK's falling edge where the slave
+    would otherwise act on them.
+    */
+
+    integer dist_i;
+    integer min_rise;
+    integer min_fall;
+    reg     cg_miso;
+    reg     cg_oe;
+    reg [2:0] cg_state;
+    begin
+
+        note("Phase 22: SPI input filters at clock level - CS_n, SCK and MOSI timing, glitches under the filter");
+        reg_write(A_SCRATCH, 8'h00);
+        spi_busy = 1'b1;
+        spi_cs_filter_probe;
+        spi_read_sck_timing(A_ID);
+        check_eq("read with clock-aligned SCK edges: PMIC_ID", rd_val, 8'hB5);
+        min_rise = 99;
+        min_fall = 99;
+        for (dist_i = 0; dist_i <= 5; dist_i = dist_i + 1) begin
+
+            spi_read_lsb_skew(7'h01, dist_i);
+            if ((rd_val == 8'h01) && (min_rise == 99)) min_rise = dist_i;
+            spi_read_lsb_skew(7'h02, dist_i);
+            if ((rd_val == 8'h3D) && (min_fall == 99)) min_fall = dist_i;
+
+        end
+        check("MOSI filter: a rising and a falling last bit are each sampled within 5 clocks", (min_rise <= 5) && (min_fall <= 5));
+        check_eq("MOSI filter: set-up clocks for a rising bit equal those for a falling bit", min_rise, min_fall);
+        spi_read_sck_fall_glitch(A_ID);
+        check_eq("SCK low glitch of 6 clocks while high (filter 8): read data unaffected", rd_val, 8'hB5);
+        spi_read_cs_glitch(A_ID, cg_miso, cg_oe, cg_state);
+        check("CS_n high glitch of 6 clocks in a read: MISO keeps the data bit", cg_miso === 1'b1);
+        check("CS_n high glitch of 6 clocks in a read: read enable stays on", cg_oe === 1'b1);
+        check_eq("CS_n high glitch of 6 clocks in a read: slave stays in S_READ", cg_state, SPI_READ);
+        check_eq("CS_n high glitch of 6 clocks in a read: read data unaffected", rd_val, 8'hB5);
+        spi_busy = 1'b0;
+
+    end
+
+endtask
+
 task extra_phases;
 
@@ -3455,4 +3751,5 @@
         end
         phase_reset_inputs;
+        if (TELEMETRY_EN) phase_spi_filter_timing;
 
     end
```

Agent's note: The only change in this pass is the rename of `dist` to `skew_clks`, in three places, all inside lines I inserted. The build and the mutation runs have not been rerun. I did not confirm that every mutant in groups 1 and 2 is killed, or that the testbench passes on the real RTL.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 23 turns, 658910 in / 40235 out, $0.837; attempt 2: 7 turns, 77381 in / 2123 out, $0.095

Testbench on the real RTL with the new checkers: survived, 86 SVA covers hit.
