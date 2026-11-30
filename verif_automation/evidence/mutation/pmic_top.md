# Mutation record: pmic_top

`rtl-systemverilog/pmic_top.sv`. Written by `tools/mutation/record.py` from `pmic_top.json`; every step run on this module is added, none is removed.

## Now

| | Mutants | Killed | Lint | Covers | Timeout | Survived | Stillborn | Not run | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mechanical | 153 | 93 | 12 | 0 | 0 | 48 | 0 | 0 | 68.6% |
| AI-written | 369 | 213 | 1 | 0 | 0 | 155 | 0 | 0 | 58.0% |
| all | 522 | 306 | 13 | 0 | 0 | 203 | 0 | 0 | 61.1% |

Survivors: 203 - 22 decided equivalent, 1 accepted, 180 a gap still to close, **0 not yet decided**. Score with the equivalent and accepted ones taken out: 63.9%.

## Survivors (203)

### `pmic_top.96.AIM.11` - The PWM synchroniser gets the fault inputs' fail-safe-high reset value, as if the PWM were a fault flag

- before: `input_sync u_osc_sync (.clk(clk), .rst_n(rst_n), .async_in(Osc_in), .sync_out(Osc_sync));`
- after: `input_sync #(.RESET_VALUE(1'b1)) u_osc_sync (.clk(clk), .rst_n(rst_n), .async_in(Osc_in), .sync_out(Osc_sync));`
- AI judgement (step 31): **plausible**, medium confidence - Osc_sync resets to 1 instead of 0 (line 96), so edge detectors in pwm_stats, pwm_mask, soft_start and strike_counter can see a different first-clocks-after-reset level.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.97.CST.1` - u_cp_sync parameter RESET_VALUE: 1'b1 -> 1'b0

- before: `input_sync #(.RESET_VALUE(1'b1)) u_cp_sync (.clk(clk), .rst_n(rst_n), .async_in(CP_trig), .sync_out(CP_sync));`
- after: `input_sync #(.RESET_VALUE(1'b0)) u_cp_sync (.clk(clk), .rst_n(rst_n), .async_in(CP_trig), .sync_out(CP_sync));`
- AI judgement (step 31): **plausible**, high confidence - CP_sync reset 1->0 (line 97) changes the CP value fault_arbiter and reg_file see for the first clocks after reset.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.98.CST.1` - u_otp_sync parameter RESET_VALUE: 1'b1 -> 1'b0

- before: `input_sync #(.RESET_VALUE(1'b1)) u_otp_sync (.clk(clk), .rst_n(rst_n), .async_in(OTP_trig), .sync_out(OTP_sync));`
- after: `input_sync #(.RESET_VALUE(1'b0)) u_otp_sync (.clk(clk), .rst_n(rst_n), .async_in(OTP_trig), .sync_out(OTP_sync));`
- AI judgement (step 31): **plausible**, high confidence - OTP_sync reset 1->0 (line 98) changes the debouncer's disagreement count at line 138 and so the timing at which OTP_sync_db releases.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.99.CST.1` - u_uvlo_sync parameter RESET_VALUE: 1'b1 -> 1'b0

- before: `input_sync #(.RESET_VALUE(1'b1)) u_uvlo_sync (.clk(clk), .rst_n(rst_n), .async_in(UVLO_trig), .sync_out(UVLO_sync));`
- after: `input_sync #(.RESET_VALUE(1'b0)) u_uvlo_sync (.clk(clk), .rst_n(rst_n), .async_in(UVLO_trig), .sync_out(UVLO_sync));`
- AI judgement (step 31): **plausible**, high confidence - UVLO_sync reset 1->0 (line 99) changes the UVLO debounce timing and the fail-safe reset behaviour into the supervisor.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.100.CST.1` - u_latch_stat_sync parameter RESET_VALUE: 1'b1 -> 1'b0

- before: `input_sync #(.RESET_VALUE(1'b1)) u_latch_stat_sync (.clk(clk), .rst_n(rst_n), .async_in(latch_stat), .sync_out(latch_stat_sync));`
- after: `input_sync #(.RESET_VALUE(1'b0)) u_latch_stat_sync (.clk(clk), .rst_n(rst_n), .async_in(latch_stat), .sync_out(latch_stat_sync));`
- AI judgement (step 31): **plausible**, high confidence - latch_stat_sync reset 1->0 (line 100) alters the latch read-back debounce timing and the supervisor start-up gating.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.114.CST.1` - u_cs_sync parameter RESET_VALUE: 1'b1 -> 1'b0

- before: `input_sync #(.RESET_VALUE(1'b1)) u_cs_sync  (.clk(clk), .rst_n(rst_n), .async_in(CS_n), .sync_out(cs_n_sync));`
- after: `input_sync #(.RESET_VALUE(1'b0)) u_cs_sync  (.clk(clk), .rst_n(rst_n), .async_in(CS_n), .sync_out(cs_n_sync));`
- AI judgement (step 31): **plausible**, high confidence - cs_n_sync resetting low (line 114) can manufacture a false chip-select assertion through the CS filter (line 162) right after reset, as the SPI comment at lines 107-109 warns.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.136.AIM.131` - The 20 ms enable debouncer is fed the combined enable (switch AND host CONTROL enable) instead of the physical switch alone, as if 'the enable' to be debounced were the supervisor's g_en

- before: `.flag_in(en_from_switch_sync),`
- after: `.flag_in(en_from_switch_sync & spi_enable),`
- AI judgement (step 31): **plausible**, high confidence - Debouncer input (line 136) becomes switch AND spi_enable, so a host disable now drags the debounced switch low, changing en_SW, the switch status bit and the press edge.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.140.AIM.105` - The CPLD's own strike trip latch_out is ORed into the SCR read-back before debouncing, as if the read-back had to follow the CPLD's drive, so the latch read-back no longer reports only the physical SCR

- before: `input_debounce u_latch_stat_sync_db (.clk(clk), .rst_n(rst_n), .flag_in(latch_stat_sync), .flag_out(latch_stat_sync_db));`
- after: `input_debounce u_latch_stat_sync_db (.clk(clk), .rst_n(rst_n), .flag_in(latch_stat_sync | latch_out), .flag_out(latch_stat_sync_db));`
- AI judgement (step 31): **plausible**, high confidence - ORing latch_out into the latch read-back (line 140) feeds the strike trip back into latch_state, which changes supervisor state and telemetry timing.
- designer's decision (step 51): **gap** - top-level supervisor handshakes are not checked to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the window trip), and no soft-start overcurrent is applied on a retry ramp, on the clock the ramp completes, or with CP high at the end of the ramp; nor is latch_stat checked to follow the SCR alone

### `pmic_top.140.AIM.80` - The latch read-back debouncer is given the enable's fail-safe-low reset value, so the SCR latch reads clear out of reset although its synchroniser resets high

- before: `input_debounce u_latch_stat_sync_db (.clk(clk), .rst_n(rst_n), .flag_in(latch_stat_sync), .flag_out(latch_stat_sync_db));`
- after: `input_debounce #(.RESET_VALUE(1'b0)) u_latch_stat_sync_db (.clk(clk), .rst_n(rst_n), .flag_in(latch_stat_sync), .flag_out(latch_stat_sync_db));`
- AI judgement (step 31): **plausible**, medium confidence - latch debouncer resets low (line 140) while its synchroniser resets high, so latch_stat_sync_db differs from reset until the 1 ms assert qualifies; this is visible in the supervisor and in reg_file.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.159.AIM.289` - The SCK glitch filter releases one clock later than it asserts, so the filtered falling SCK edge is delayed one clock relative to the rising edge and to MOSI.

- before: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b0))`
- after: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS + 1), .RESET_VALUE(1'b0))`
- AI judgement (step 31): **plausible**, high confidence - SCK release filter becomes 9 clocks (line 159), delaying the falling SCK edge relative to the MOSI and CS filters and shifting SPI sampling.
- designer's decision (step 40): **gap** - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length

### `pmic_top.159.CST.1` - u_sck_filt parameter RESET_VALUE: 1'b0 -> 1'b1

- before: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b0))`
- after: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b1))`
- AI judgement (step 31): **plausible**, high confidence - SCK filter resets high (line 159) while the synchroniser resets low, which manufactures an SCK edge after reset.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.162.AIM.238` - The CS_n glitch filter is given half the SPI filter length, as if chip select only had to beat the first SCK edge, against the header's rule that all three SPI filters carry identical parameters

- before: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b1))`
- after: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS/2), .RELEASE_CLKS(SPI_FILTER_CLKS/2), .RESET_VALUE(1'b1))`
- AI judgement (step 31): **plausible**, high confidence - CS filter shortened to 4 clocks (line 162) breaks the identical-filter rule, so CS timing against SCK and MOSI changes.
- designer's decision (step 40): **gap** - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length

### `pmic_top.162.AIM.347` - The CS_n glitch filter takes one clock longer to see chip select go high (deselect) than to see it go low, unlike the SCK and MOSI filters.

- before: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b1))`
- after: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS+1), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b1))`
- AI judgement (step 31): **plausible**, high confidence - CS filter ASSERT_CLKS is 9 (line 162). Since flag_in is cs_n, that delays the rising (deselect) edge by a clock, which changes SPI transaction end timing.
- designer's decision (step 40): **gap** - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length

### `pmic_top.162.AIM.348` - The CS_n glitch filter takes one clock longer to see chip select go low (select) than to see it go high, so selection is skewed against the SCK and MOSI filters.

- before: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b1))`
- after: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS+1), .RESET_VALUE(1'b1))`
- AI judgement (step 31): **plausible**, high confidence - CS filter RELEASE_CLKS is 9 (line 162), delaying the falling (select) edge by a clock relative to SCK and MOSI.
- designer's decision (step 40): **gap** - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length

### `pmic_top.162.CST.1` - u_cs_filt parameter RESET_VALUE: 1'b1 -> 1'b0

- before: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b1))`
- after: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b0))`
- AI judgement (step 31): **plausible**, high confidence - CS filter resets low (line 162), so spi_slave sees chip select asserted out of reset.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.165.AIM.290` - The MOSI glitch filter asserts one clock later than it releases, so rising data bits are delayed one clock more than falling ones relative to the filtered SCK.

- before: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b0))`
- after: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS + 1), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b0))`
- AI judgement (step 31): **plausible**, high confidence - MOSI rising edges are delayed one clock more than falling ones (line 165), skewing the data against the filtered SCK.
- designer's decision (step 40): **gap** - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length

### `pmic_top.165.CST.1` - u_mosi_filt parameter RESET_VALUE: 1'b0 -> 1'b1

- before: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b0))`
- after: `input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b1))`
- AI judgement (step 31): **plausible**, high confidence - MOSI filter resets high (line 165) against a low-resetting synchroniser, so spi_slave sees a spurious data level after reset.
- designer's decision (step 39): **gap** - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release

### `pmic_top.227.EDG.1` - posedge clk -> negedge clk

- before: `always_ff @(posedge clk or negedge rst_n) begin`
- after: `always_ff @(negedge clk or negedge rst_n) begin`
- AI judgement (step 31): **plausible**, high confidence - Clocking the edge-detect delay flop on negedge clk (line 227) changes its timing relative to en_from_switch_sync_db, so the en_switch_rise pulse changes.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.234.CSK.1` - if (!rst_n) -> if (1'b0): never taken

- before: `if(!rst_n)begin`
- after: `if(1'b0)begin`
- AI judgement (step 31): **equivalent**, medium confidence - Without reset the flop (line 242) follows en_from_switch_sync_db, which is async-reset to 0 and needs 20 ms to rise. A stale d=1 can only coexist with db=0, so ~d&db (line 254) stays 0; only a time-0 X would differ, and X&0 is 0.
- designer's decision (step 33): **equivalent** - the switch-press delay flop's reset value never matters: en_from_switch_sync_db resets to 0 and needs 20 ms to rise, so ~d & db is 0 through and after reset whatever d holds, and d reloads on the first clock

### `pmic_top.236.CST.1` - 0 -> 1

- before: `en_from_switch_sync_db_d <= 0;`
- after: `en_from_switch_sync_db_d <= 1;`
- AI judgement (step 31): **equivalent**, medium confidence - d resets to 1 instead of 0 (line 236), but db also resets to 0 (RESET_VALUE 0, line 134) and needs 20 ms to rise. ~d&db is 0 either way, and d reloads db on the first clock after reset.
- designer's decision (step 33): **equivalent** - the switch-press delay flop's reset value never matters: en_from_switch_sync_db resets to 0 and needs 20 ms to rise, so ~d & db is 0 through and after reset whatever d holds, and d reloads on the first clock

### `pmic_top.236.SDL.1` - delete 'en_from_switch_sync_db_d <= 0;'

- before: `en_from_switch_sync_db_d <= 0;`
- after: `;`
- AI judgement (step 31): **equivalent**, medium confidence - Deleting the reset assignment (line 236) leaves d holding or X through reset. db is reset to 0 and cannot rise for 20 ms, so en_switch_rise (line 254) is 0 either way, and d reloads on the first clock after release.
- designer's decision (step 33): **equivalent** - the switch-press delay flop's reset value never matters: en_from_switch_sync_db resets to 0 and needs 20 ms to rise, so ~d & db is 0 through and after reset whatever d holds, and d reloads on the first clock

### `pmic_top.242.AIM.28` - The switch-press edge detector's delayed copy is taken from the undebounced synchronised switch instead of the debounced one it is compared with

- before: `en_from_switch_sync_db_d <= en_from_switch_sync_db;`
- after: `en_from_switch_sync_db_d <= en_from_switch_sync;`
- AI judgement (step 31): **plausible**, high confidence - The delayed copy tracks the undebounced switch (line 242), so by the time the debounced switch rises the delayed copy is already 1 and the press pulse is lost or mistimed.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.242.AIM.304` - The switch-press edge detector's delayed copy only updates while the host CONTROL enable is set, so it goes stale while the host has disabled the converter

- before: `en_from_switch_sync_db_d <= en_from_switch_sync_db;`
- after: `if (spi_enable) begin / en_from_switch_sync_db_d <= en_from_switch_sync_db; / end`
- AI judgement (step 31): **plausible**, high confidence - d only updates while spi_enable=1 (line 242), so it goes stale while the host has disabled, changing en_switch_rise (line 254) and the restore behaviour.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.242.STK.2` - en_from_switch_sync_db_d stuck at all-ones (was 'en_from_switch_sync_db')

- before: `en_from_switch_sync_db_d <= en_from_switch_sync_db;`
- after: `en_from_switch_sync_db_d <= '1;`
- AI judgement (step 31): **plausible**, high confidence - d stuck at 1 (line 242) makes en_switch_rise permanently 0, so the switch press can no longer override a host disable.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.248.AIM.161` - The switch-press pulse en_switch_rise is registered, so it reaches reg_file one clock after the debounced switch rises instead of on the same clock

- before: `always_comb begin /  / /* / Purpose: Edge detection on the physical enable switch signal synced and debounced / */ /  / en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `always_ff @(posedge clk or negedge rst_n) begin /  / /* / Purpose: Edge detection on the physical enable switch signal synced and debounced / */ /  / if (!rst_n) en_switch_rise <= 1'b0; / else        en_switch_rise <= ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- AI judgement (step 31): **plausible**, high confidence - Registering en_switch_rise delays the spi_enable restore in reg_file (line 1013) by one clock, which is visible in en and the state.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.254.AIM.15` - Switch-press edge detector compares the delayed debounced copy with the synchronised but undebounced switch

- before: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync;`
- AI judgement (step 31): **plausible**, high confidence - The rise term uses the undebounced switch (line 254), so the pulse fires during the debounce window, well before the debounced press.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.254.AIM.176` - The switch-press pulse is taken as a rise of the combined enable (switch AND host CONTROL enable), so it is masked exactly when the host has disabled the converter, which is the one case the press is there to override

- before: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db & spi_enable;`
- AI judgement (step 31): **plausible**, high confidence - Masking the pulse with spi_enable (line 254) removes the only case where it matters, a press while the host has disabled.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.254.AIM.187` - The switch-press pulse is suppressed while the host enable is still set, as if it were only needed to lift a veto already in place. reg_file's rule that the physical switch wins a same-clock collision with a host disable is lost.

- before: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db & ~spi_enable;`
- AI judgement (step 31): **plausible**, high confidence - Masking with ~spi_enable (line 254) loses the switch-wins rule on a same-clock collision with a host disable commit.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.254.AIM.4` - The switch edge detector fires on the falling edge of the debounced switch (release) instead of the rising edge (press)

- before: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `en_switch_rise = en_from_switch_sync_db_d & ~en_from_switch_sync_db;`
- AI judgement (step 31): **plausible**, high confidence - The pulse fires on switch release instead of press (line 254), so the spi_enable restore happens at the wrong time.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.254.AIM.42` - The switch-press detector fires on any change of the debounced switch (press and release) instead of on the press only

- before: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `en_switch_rise = en_from_switch_sync_db_d ^ en_from_switch_sync_db;`
- AI judgement (step 31): **plausible**, high confidence - XOR (line 254) also fires on release, so a release re-enables the host veto.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.254.CTD.2` - drop the term 'en_from_switch_sync_db'

- before: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `en_switch_rise = ~en_from_switch_sync_db_d;`
- AI judgement (step 31): **plausible**, high confidence - Dropping the db term (line 254) makes the pulse high whenever d=0, which holds spi_enable at 1 and defeats the host disable.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.254.CTN.1` - negate the term 'en_from_switch_sync_db'

- before: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `en_switch_rise = ~en_from_switch_sync_db_d & ~(en_from_switch_sync_db);`
- AI judgement (step 31): **plausible**, high confidence - Negating db (line 254) makes the pulse fire while the switch is low, which holds spi_enable high.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.254.DLY.2` - en_from_switch_sync_db -> en_from_switch_sync_db_d

- before: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;`
- after: `en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db_d;`
- AI judgement (step 31): **plausible**, high confidence - ~d & d (line 254) is constant 0, so the press pulse never fires and the switch override is lost.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.263.AIM.223` - soft_start's SS_done handshake is registered once more at the top level before the supervisor, so the end of the ramp is acted on one clock late

- before: `supervisor u_supervisor ( .clk(clk), / .SS_done(SS_done),`
- after: `logic SS_done_q; / always_ff @(posedge clk or negedge rst_n) begin / if (!rst_n) SS_done_q <= 1'b0; / else        SS_done_q <= SS_done; / end / supervisor u_supervisor ( .clk(clk), / .SS_done(SS_done_q),`
- AI judgement (step 31): **plausible**, medium confidence - Delaying SS_done by one flop (line 263) moves the S_SS to S_RUN handover one clock later, which is visible on run_active, En and the state.
- designer's decision (step 51): **gap** - top-level supervisor handshakes are not checked to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the window trip), and no soft-start overcurrent is applied on a retry ramp, on the clock the ramp completes, or with CP high at the end of the ramp; nor is latch_stat checked to follow the SCR alone

### `pmic_top.263.AIM.224` - fault_arbiter's RUN window trip is retimed through a flop before the supervisor to break the counter-compare path, so the S_RUN to S_HICCUP exit lands one clock after the trip

- before: `supervisor u_supervisor ( .clk(clk), / .SS_done(SS_done), / .rst_n(rst_n), / .en_SW(en_from_switch_sync_db), / .spi_enable(spi_enable), / .latch_state(latch_stat_sync_db), / .OTP(OTP_sync_db), / .window_trip_SS(window_trip_SS), / .window_trip(window_trip),`
- after: `logic window_trip_q; / always_ff @(posedge clk or negedge rst_n) begin / if (!rst_n) window_trip_q <= 1'b0; / else        window_trip_q <= window_trip; / end / supervisor u_supervisor ( .clk(clk), / .SS_done(SS_done), / .rst_n(rst_n), / .en_SW(en_from_switch_sync_db), / .spi_enable(spi_enable), / .latch_state(latch_stat_sync_db), / .OTP(OTP_sync_db), / .window_trip_SS(window_trip_SS), / .window_trip(window_trip_q),`
- AI judgement (step 31): **plausible**, high confidence - Delaying window_trip by one flop (line 263) moves the S_RUN to S_HICCUP transition one clock later, which is visible on En.
- designer's decision (step 51): **gap** - top-level supervisor handshakes are not checked to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the window trip), and no soft-start overcurrent is applied on a retry ramp, on the clock the ramp completes, or with CP high at the end of the ramp; nor is latch_stat checked to follow the SCR alone

### `pmic_top.264.AIM.178` - The supervisor holds in S_SS after the ramp is done until the live valley-current comparator is clear, treating 'do not hand over to RUN in overcurrent' as a condition of the ramp handshake

- before: `.SS_done(SS_done),`
- after: `.SS_done(SS_done & ~CP_sync),`
- AI judgement (step 31): **plausible**, high confidence - SS_done gated by ~CP_sync (line 264) holds S_SS while the comparator is high, delaying the handover to S_RUN.
- designer's decision (step 51): **gap** - top-level supervisor handshakes are not checked to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the window trip), and no soft-start overcurrent is applied on a retry ramp, on the clock the ramp completes, or with CP high at the end of the ramp; nor is latch_stat checked to follow the SCR alone

### `pmic_top.266.ICS.1` - u_supervisor: .en_SW and .spi_enable swapped

- before: `.en_SW(en_from_switch_sync_db),`
- after: `.en_SW(spi_enable),`
- AI judgement (step 31): **plausible**, high confidence - en_SW takes spi_enable (line 266), so g_en = spi_enable & spi_enable and the physical switch no longer gates the converter.
- designer's decision (step 32): **equivalent** - both ports of the swap feed only a symmetric AND or OR (supervisor g_en, MISO, pgood_gen, fault_cause convertor_running and OC bit, fault_LED Green_LED and Red_LED1), so swapping them changes nothing

### `pmic_top.267.AIM.182` - The supervisor's host enable is ORed with the switch-press pulse at the top level, so a fresh press overrides a host disable on the press clock itself. reg_file already restores spi_enable on the next clock, so the override lands a clock early.

- before: `.spi_enable(spi_enable),`
- after: `.spi_enable(spi_enable | en_switch_rise),`
- AI judgement (step 31): **plausible**, high confidence - ORing the press pulse into spi_enable (line 267) gives the supervisor g_en one clock before reg_file restores it, so the S_OFF to S_SS transition and En change timing.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.269.AIM.305` - Over-temperature is masked at the supervisor whenever debounced UVLO is also asserted, as if UVLO outranked OTP

- before: `.OTP(OTP_sync_db),`
- after: `.OTP(OTP_sync_db & ~UVLO_sync_db),`
- AI judgement (step 31): **equivalent**, high confidence - In the supervisor OTP is only used OR-ed with UVLO (lines 141, 156, 181, 201) or as ~OTP & ~UVLO in en (line 275). When UVLO=1 the OTP term is redundant, so masking OTP with ~UVLO changes no next_state or en.
- designer's decision (step 34): **equivalent** - the added term is already implied where the input is read: OTP only matters to the supervisor OR-ed with UVLO; hiccup_done is read only after the OTP and UVLO checks of S_HICCUP have passed; fault_cause reads window_trip only OR-ed with window_trip_SS

### `pmic_top.270.AIM.222` - A completed ramp outranks a soft-start overcurrent trip: window_trip_SS is masked by SS_done at the supervisor, so a same-clock trip hands over to S_RUN instead of hiccuping

- before: `.window_trip_SS(window_trip_SS),`
- after: `.window_trip_SS(window_trip_SS & ~SS_done),`
- AI judgement (step 31): **plausible**, medium confidence - If window_trip_SS and SS_done are high together in S_SS, the original goes to S_HICCUP (line 161 outranks 166) and the mutant goes to S_RUN. I can't rule out that same-clock case.
- designer's decision (step 51): **gap** - top-level supervisor handshakes are not checked to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the window trip), and no soft-start overcurrent is applied on a retry ramp, on the clock the ramp completes, or with CP high at the end of the ramp; nor is latch_stat checked to follow the SCR alone

### `pmic_top.270.AIM.312` - Soft-start overcurrent trip is honoured only on the first start (no strikes outstanding), forgetting retry ramps after a hiccup

- before: `.window_trip_SS(window_trip_SS),`
- after: `.window_trip_SS(window_trip_SS & (strike_level == '0)),`
- AI judgement (step 31): **plausible**, high confidence - Line 270 masks window_trip_SS when strike_level != 0, so retry ramps after a hiccup can no longer take S_SS to S_HICCUP (supervisor.sv:161). That is a real behaviour change.
- designer's decision (step 51): **gap** - top-level supervisor handshakes are not checked to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the window trip), and no soft-start overcurrent is applied on a retry ramp, on the clock the ramp completes, or with CP high at the end of the ramp; nor is latch_stat checked to follow the SCR alone

### `pmic_top.272.AIM.345` - Supervisor ignores the CPLD's own strike latch while in soft start, so the hard-fault rule is applied in every state except S_SS.

- before: `.latch_assert(latch_out),`
- after: `.latch_assert(latch_out & ~ss_active),`
- AI judgement (step 31): **equivalent**, high confidence - latch_out is set only by strike_counter on hiccup_entry, with the state already S_HICCUP. The supervisor forces S_OFF on latch_assert from S_HICCUP, and S_OFF refuses to start while latch_assert is set (supervisor.sv:141, 201). latch_out is set-only and cleared only by reset, so S_SS can never be active with latch_out=1. Masking it with ~ss_active therefore never changes line 156 or 275.
- designer's decision (step 35): **equivalent** - latch_out is set one clock after hiccup entry and cleared only by rst_n; from then the supervisor goes to S_OFF and never starts, so S_SS, the arbiter's windows (already cleared outside S_SS/S_RUN) and hiccup_done are never used again while it is set

### `pmic_top.274.AIM.315` - The hiccup exit waits for debounced over-temperature to clear as well as the cool-down timer

- before: `.hiccup_done(hiccup_done),`
- after: `.hiccup_done(hiccup_done & ~OTP_sync_db),`
- AI judgement (step 31): **equivalent**, high confidence - hiccup_done is used only in the S_HICCUP branch (supervisor.sv:206). OTP is tested first there (line 201) and sends the FSM to S_OFF. Whenever hiccup_done is evaluated, OTP_sync_db is 0, so the ~OTP_sync_db term is always 1.
- designer's decision (step 34): **equivalent** - the added term is already implied where the input is read: OTP only matters to the supervisor OR-ed with UVLO; hiccup_done is read only after the OTP and UVLO checks of S_HICCUP have passed; fault_cause reads window_trip only OR-ed with window_trip_SS

### `pmic_top.274.AIM.324` - The hiccup exit also waits for debounced UVLO to clear as well as the cool-down timer

- before: `.hiccup_done(hiccup_done),`
- after: `.hiccup_done(hiccup_done & ~UVLO_sync_db),`
- AI judgement (step 31): **equivalent**, high confidence - hiccup_done is used only in the S_HICCUP branch (supervisor.sv:206). UVLO is tested earlier in the same branch (line 201) and sends the FSM to S_OFF. Whenever hiccup_done is evaluated, UVLO_sync_db is 0, so the ~UVLO_sync_db term is always 1.
- designer's decision (step 34): **equivalent** - the added term is already implied where the input is read: OTP only matters to the supervisor OR-ed with UVLO; hiccup_done is read only after the OTP and UVLO checks of S_HICCUP have passed; fault_cause reads window_trip only OR-ed with window_trip_SS

### `pmic_top.287.AIM.170` - fault_arbiter's valley-sample lookback BLANK_CLKS is sized from the LM5106 turn-on shrinkage (7 clocks, 140 ns), as if the blanking had to cover the gate driver's delay, instead of the module's 5-clock (100 ns) default

- before: `fault_arbiter u_fault_arbiter ( .clk(clk),`
- after: `fault_arbiter #(.BLANK_CLKS(ns_to_clks(LM5106_SHRINK_NS))) u_fault_arbiter ( .clk(clk),`
- AI judgement (step 31): **plausible**, high confidence - BLANK_CLKS goes from 5 to 7, which moves the lookback depth of the cp_delay sample (fault_arbiter.sv:79, 158, 206). Different CP pulse timings can be counted differently.
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.288.AIM.269` - fault_arbiter is held in reset while the CPLD's strike latch is set

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & ~latch_out),`
- AI judgement (step 31): **equivalent**, medium confidence - latch_out is set on the edge after hiccup entry, when the state is already S_HICCUP. fault_arbiter already clears its shifters, counts and cp_delay whenever neither run nor ss is active (fault_arbiter.sv:150, 221), and that happens on the same edge. After the latch is set the FSM can never reach S_SS or S_RUN, so the reset only re-applies a state that is already cleared. pwm_sync_d held at 0 is unused outside run/ss.
- designer's decision (step 35): **equivalent** - latch_out is set one clock after hiccup entry and cleared only by rst_n; from then the supervisor goes to S_OFF and never starts, so S_SS, the arbiter's windows (already cleared outside S_SS/S_RUN) and hiccup_done are never used again while it is set

### `pmic_top.288.AIM.356` - fault_arbiter is held in reset while the host CONTROL enable is clear, so its window counts and CP history restart on every host disable.

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & spi_enable),`
- AI judgement (step 31): **plausible**, high confidence - A host disable asynchronously resets the arbiter while the FSM is still in S_RUN or S_SS for one clock. This can suppress a window_trip or fault count that fault_cause and the telemetry would otherwise see (fault_arbiter.sv:240-241), and it also changes pwm_sync_d.
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.289.AIM.333` - A host-written RUN trip threshold of zero is raised to one at fault_arbiter

- before: `.trip_run(trip_run),`
- after: `.trip_run((trip_run == '0) ? TRIP_W'(1) : trip_run),`
- AI judgement (step 31): **equivalent**, high confidence - reg_file clamps trip_run to [1, WINDOW_RUN] (reg_file.sv:397) and resets it to 12 (line 840). The TELEMETRY_EN=1 build is used, so trip_run is never 0 and the ternary always passes trip_run through.
- designer's decision (step 36): **equivalent** - reg_file clamps the register to a non-zero minimum and resets it to a non-zero default (the SPI-less build ties it to the same constant), so the zero case the edit adds is unreachable

### `pmic_top.289.AIM.354` - The host-written RUN trip threshold is capped at the default, so it can be lowered but never raised

- before: `.trip_run(trip_run),`
- after: `.trip_run((trip_run > TRIP_W'(TRIP_RUN_DEFAULT)) ? TRIP_W'(TRIP_RUN_DEFAULT) : trip_run),`
- AI judgement (step 31): **plausible**, high confidence - The legal host range is 1..16 and the default is 12. Capping at 12 changes window_trip (fault_arbiter.sv:240) whenever the host writes a value above 12.
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.290.AIM.181` - fault_arbiter's soft-start trip threshold is floored at the RUN threshold, enforcing the package note that S_SS is 'more tolerant', so a legal host write of trip_ss below trip_run is overridden

- before: `.trip_ss(trip_ss),`
- after: `.trip_ss((trip_ss < trip_run) ? trip_run : trip_ss),`
- AI judgement (step 31): **plausible**, high confidence - A legal host write of trip_ss below trip_run (for example 1) is overridden to trip_run, which changes the window_trip_SS threshold (fault_arbiter.sv:241).
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.290.AIM.349` - A host-written soft-start trip threshold of zero is silently raised to one at fault_arbiter

- before: `.trip_ss(trip_ss),`
- after: `.trip_ss((trip_ss == '0) ? TRIP_W'(1) : trip_ss),`
- AI judgement (step 31): **equivalent**, high confidence - reg_file clamps trip_ss to [1, WINDOW_SS] (reg_file.sv:412) and resets it to 28 (line 841). It is never 0, so the ternary always passes trip_ss through.
- designer's decision (step 36): **equivalent** - reg_file clamps the register to a non-zero minimum and resets it to a non-zero default (the SPI-less build ties it to the same constant), so the zero case the edit adds is unreachable

### `pmic_top.293.AIM.89` - fault_arbiter's valley-sample cycle boundary is taken from the masked, registered gate PWM_out instead of the synchronised modulator PWM, so each per-cycle CP sample lands one clock after the modulator's turn-on edge

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(PWM_out),`
- AI judgement (step 31): **plausible**, high confidence - PWM_out comes from pwm_mask, so its rising edge is later than Osc_sync and gated by the duty mask. This shifts the pwm_rise sampling instant (fault_arbiter.sv:126) and can drop it entirely when masked.
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.293.AIM.94` - fault_arbiter's per-cycle CP sample is taken at high-side turn-off (the falling PWM edge, near peak current) instead of at turn-on (the valley), mixing up which edge ends low-side conduction

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(~Osc_sync),`
- AI judgement (step 31): **plausible**, high confidence - The inverted PWM makes pwm_rise (fault_arbiter.sv:126) fire at the falling edge of Osc_sync. Samples then come from a different point in the cycle, so the CP count changes.
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.294.AIM.60` - fault_arbiter's current flag is wired to the raw CP_trig pin instead of its synchronised copy, while its cycle boundary still comes from the synchronised PWM

- before: `.cp_sync(CP_sync),`
- after: `.cp_sync(CP_trig),`
- AI judgement (step 31): **plausible**, high confidence - The raw asynchronous CP_trig replaces the synchronised copy, so the cp_delay shifter (fault_arbiter.sv:158) sees it without synchronisation or the reset-high value. Counting can differ.
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.295.AIM.177` - fault_arbiter's soft-start scope is limited to the unfinished ramp (S_SS and not SS_done), so on the last S_SS clock it sees neither state active and clears both windows and the CP history

- before: `.ss_active(ss_active),`
- after: `.ss_active(ss_active & ~SS_done),`
- AI judgement (step 31): **plausible**, high confidence - On the final S_SS clock SS_done=1, so the arbiter sees neither state active and clears its windows and counts (fault_arbiter.sv:221). The soft-start count that should hold through S_RUN for telemetry is lost.
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.295.AIM.297` - fault_arbiter's soft-start window is only armed on the first start (no strikes outstanding), forgetting the retry ramps after a hiccup

- before: `.ss_active(ss_active),`
- after: `.ss_active(ss_active & (strike_level == '0)),`
- AI judgement (step 31): **plausible**, high confidence - On retry ramps (strike_level != 0) the arbiter sees ss_active=0. It never counts and never trips in S_SS, and it clears its window, so behaviour differs.
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.295.AIM.45` - fault_arbiter's soft-start gate is wired to the gate-driver enable En, so window_trip_SS is not limited to S_SS and can assert in S_RUN from the frozen soft-start count

- before: `.ss_active(ss_active),`
- after: `.ss_active(En),`
- AI judgement (step 31): **plausible**, high confidence - En is high in S_RUN as well as S_SS. The frozen soft-start count can then raise window_trip_SS in S_RUN, which fault_cause logs. It also changes when the windows clear (fault_arbiter.sv:241).
- designer's decision (step 52): **gap** - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window

### `pmic_top.300.AIM.190` - hiccup_timer's cool-down counter is sized from the default 5 ms base instead of the largest legal host-written base (HICCUP_BASE_MAX_CLKS), which is the sizing mistake the package warns against

- before: `hiccup_timer u_hiccup_timer ( .clk(clk),`
- after: `hiccup_timer #(.TIMER_W($clog2((HICCUP_BASE_DEFAULT_CLKS << (MAX_STRIKES_DEFAULT-1)) + 1))) / u_hiccup_timer ( .clk(clk),`
- AI judgement (step 31): **plausible**, high confidence - TIMER_W falls from 22 to 20 bits. A legal 20 ms base (1,000,000 clocks) shifted by strike_level overflows 20 bits, so cool_down_target truncates and the cool-down changes (hiccup_timer.sv:56).
- designer's decision (step 53): **gap** - hiccup cool-down length is checked only within a range: needs a clock-exact cool-down at each strike level, a host-written base above 5 ms (up to 20 ms) at the top strike level, and an overcurrent in the retry soft start

### `pmic_top.300.AIM.221` - The hiccup_done handshake from hiccup_timer is registered once more at the top level before the supervisor, so the cool-down end is acted on one clock late

- before: `hiccup_timer u_hiccup_timer ( .clk(clk), / .rst_n(rst_n), / .base_clks(hiccup_base), / .hiccup_active(hiccup_active), / .strike_level(strike_level), / .hiccup_done(hiccup_done) / );`
- after: `logic hiccup_done_tmr; / hiccup_timer u_hiccup_timer ( .clk(clk), / .rst_n(rst_n), / .base_clks(hiccup_base), / .hiccup_active(hiccup_active), / .strike_level(strike_level), / .hiccup_done(hiccup_done_tmr) / ); / always_ff @(posedge clk or negedge rst_n) begin / if (!rst_n) hiccup_done <= 1'b0; / else        hiccup_done <= hiccup_done_tmr; / end`
- AI judgement (step 31): **plausible**, high confidence - hiccup_done reaches the supervisor one clock later, so S_HICCUP lasts one clock longer and the S_SS/En timing at the ports shifts.
- designer's decision (step 53): **gap** - hiccup cool-down length is checked only within a range: needs a clock-exact cool-down at each strike level, a host-written base above 5 ms (up to 20 ms) at the top strike level, and an overcurrent in the retry soft start

### `pmic_top.302.AIM.155` - hiccup_timer is handed hiccup_base minus one, an off-by-one 'fix' for its counter matching at the target, which shortens every cool-down by 2**strike_level clocks

- before: `.base_clks(hiccup_base),`
- after: `.base_clks(hiccup_base - 1'b1),`
- AI judgement (step 31): **plausible**, high confidence - base_clks-1 shortens the cool-down target by 2**strike_level clocks (hiccup_timer.sv:56). The exit from S_HICCUP, and so En, moves earlier.
- designer's decision (step 53): **gap** - hiccup cool-down length is checked only within a range: needs a clock-exact cool-down at each strike level, a host-written base above 5 ms (up to 20 ms) at the top strike level, and an overcurrent in the retry soft start

### `pmic_top.302.AIM.267` - hiccup_timer is handed the host cool-down base plus one clock

- before: `.base_clks(hiccup_base),`
- after: `.base_clks(hiccup_base + 1'b1),`
- AI judgement (step 31): **plausible**, high confidence - base_clks+1 lengthens the cool-down by 2**strike_level clocks (hiccup_timer.sv:56), shifting the S_HICCUP exit.
- designer's decision (step 53): **gap** - hiccup cool-down length is checked only within a range: needs a clock-exact cool-down at each strike level, a host-written base above 5 ms (up to 20 ms) at the top strike level, and an overcurrent in the retry soft start

### `pmic_top.302.AIM.332` - A host-written hiccup base of zero falls back to the 5 ms default at hiccup_timer

- before: `.base_clks(hiccup_base),`
- after: `.base_clks((hiccup_base == '0) ? HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS) : hiccup_base),`
- AI judgement (step 31): **equivalent**, high confidence - reg_file clamps hiccup_base to at least ms_to_clks(1) (reg_file.sv:489) and resets it to the 5 ms default (line 844). It is never 0, so the ternary never selects the default.
- designer's decision (step 36): **equivalent** - reg_file clamps the register to a non-zero minimum and resets it to a non-zero default (the SPI-less build ties it to the same constant), so the zero case the edit adds is unreachable

### `pmic_top.302.AIM.352` - The host-written hiccup base is capped at the 5 ms default, so it can be shortened but never lengthened

- before: `.base_clks(hiccup_base),`
- after: `.base_clks((hiccup_base > HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)) ? HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS) : hiccup_base),`
- AI judgement (step 31): **plausible**, high confidence - The legal host range is 1 ms to 20 ms. Capping at the 5 ms default shortens any longer host-written cool-down.
- designer's decision (step 53): **gap** - hiccup cool-down length is checked only within a range: needs a clock-exact cool-down at each strike level, a host-written base above 5 ms (up to 20 ms) at the top strike level, and an overcurrent in the retry soft start

### `pmic_top.303.AIM.132` - hiccup_timer is kept armed through the soft-start retry as well as S_HICCUP, as if cool-down plus re-ramp were one episode, so hiccup_done is not cleared on leaving S_HICCUP for S_SS

- before: `.hiccup_active(hiccup_active),`
- after: `.hiccup_active(hiccup_active | ss_active),`
- AI judgement (step 31): **plausible**, high confidence - The timer stays armed through S_SS, so hiccup_done is not cleared on S_HICCUP to S_SS (hiccup_timer.sv:89). A trip in S_SS then re-enters S_HICCUP and exits immediately on the stale flag, skipping the cool-down.
- designer's decision (step 53): **gap** - hiccup cool-down length is checked only within a range: needs a clock-exact cool-down at each strike level, a host-written base above 5 ms (up to 20 ms) at the top strike level, and an overcurrent in the retry soft start

### `pmic_top.304.AIM.335` - hiccup_timer sees a zero strike level once the CPLD strike latch is set, as if latched meant no strikes

- before: `.strike_level(strike_level),`
- after: `.strike_level(strike_level & {STRIKE_W{~latch_out}}),`
- AI judgement (step 31): **equivalent**, high confidence - latch_out is set only on hiccup entry, in the cycle after the FSM enters S_HICCUP. From then on the supervisor forces S_OFF on latch_assert (supervisor.sv:201), so the timer's only output, hiccup_done, is never acted on while latch_out=1. S_HICCUP is never re-entered, and the timer clears in S_OFF. Truncating strike_level to 0 therefore changes nothing observable.
- designer's decision (step 35): **equivalent** - latch_out is set one clock after hiccup entry and cleared only by rst_n; from then the supervisor goes to S_OFF and never starts, so S_SS, the arbiter's windows (already cleared outside S_SS/S_RUN) and hiccup_done are never used again while it is set

### `pmic_top.307.AIM.211` - latch_out is retimed through an extra output flop 'because it drives the SCR gate', though the header says it is driven straight from strike_counter's latch_assert

- before: ` / strike_counter u_strike_counter ( .clk(clk), / .rst_n(rst_n), / .max_strikes(max_strikes), / .clean_run_target(clean_run_target), / .pwm_sync(Osc_sync), / .hiccup_active(hiccup_active), / .run_active(run_active), / .window_trip(window_trip), / .strike_level(strike_level), / .latch_assert(latch_out) / );`
- after: `logic latch_assert_q;   // strike_counter's latch_assert, before the output register / strike_counter u_strike_counter ( .clk(clk), / .rst_n(rst_n), / .max_strikes(max_strikes), / .clean_run_target(clean_run_target), / .pwm_sync(Osc_sync), / .hiccup_active(hiccup_active), / .run_active(run_active), / .window_trip(window_trip), / .strike_level(strike_level), / .latch_assert(latch_assert_q) / ); / always_ff @(posedge clk or negedge rst_n) begin / if (!rst_n) begin latch_out <= 1'b0; end / else begin latch_out <= latch_assert_q; end / end`
- AI judgement (step 31): **plausible**, high confidence - latch_out is a port and also feeds the supervisor, fault_cause and fault_LED. An extra flop delays its rise by one clock, so the cycle-level output timing changes.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.309.AIM.159` - strike_counter is reset whenever the debounced enable switch is off, as if cycling the switch earned a fresh set of strikes, though latch_assert must be cleared only by rst_n together with the physical SCR

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & en_from_switch_sync_db),`
- AI judgement (step 31): **plausible**, high confidence - Switching off the debounced enable resets strike_counter, clearing strike_level and the set-only latch_assert (strike_counter.sv:125-128), which is visible at latch_out.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.309.AIM.246` - strike_counter is also reset while the host CONTROL enable is clear, as if a host disable earned a fresh set of strikes.

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & spi_enable),`
- AI judgement (step 31): **plausible**, high confidence - A host disable (spi_enable=0) resets strike_counter, clearing strike_level and latch_assert (strike_counter.sv:125-128). That is directly observable.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.309.AIM.359` - strike_counter is cleared by a fresh enable-switch press, as if re-pressing the switch earned a new set of strikes

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & ~en_switch_rise),`
- AI judgement (step 31): **plausible**, high confidence - A switch-rise pulse resets strike_counter, clearing strikes and the latch. This is reachable on the debounced enable edge.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.310.AIM.317` - A host-written strike limit of zero is silently raised to one at the strike_counter

- before: `.max_strikes(max_strikes),`
- after: `.max_strikes((max_strikes == '0) ? STRIKE_W'(1) : max_strikes),`
- AI judgement (step 31): **equivalent**, high confidence - reg_file clamps max_strikes to [1, MAX_STRIKES_DEFAULT] (reg_file.sv:429-431) and resets it to 3 (line 842). It is never 0, so the ternary always passes it through.
- designer's decision (step 36): **equivalent** - reg_file clamps the register to a non-zero minimum and resets it to a non-zero default (the SPI-less build ties it to the same constant), so the zero case the edit adds is unreachable

### `pmic_top.311.AIM.142` - strike_counter is handed the clean-run target minus one, taking the counter to count from zero to target-1, although it clears strikes when clean_counter equals the target itself

- before: `.clean_run_target(clean_run_target),`
- after: `.clean_run_target(clean_run_target - 1'b1),`
- AI judgement (step 31): **plausible**, high confidence - A target one lower makes the clean-run clear (strike_counter.sv:140, 184) happen one cycle earlier. The change is also visible through strike_level and the hiccup timing it controls.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.311.AIM.263` - strike_counter is handed the clean-run target plus one, so the clean-run streak needs one more cycle than the host configured

- before: `.clean_run_target(clean_run_target),`
- after: `.clean_run_target(clean_run_target + 1'b1),`
- AI judgement (step 31): **plausible**, high confidence - A target one higher delays the strike clear by one switching cycle (strike_counter.sv:140, 184). The change shows in strike_level and in the cool-down length.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.311.AIM.334` - A host-written clean-run target of zero falls back to the default CLEAN_RUN_CYCLES at strike_counter

- before: `.clean_run_target(clean_run_target),`
- after: `.clean_run_target((clean_run_target == '0) ? CLEAN_RUN_W'(CLEAN_RUN_CYCLES) : clean_run_target),`
- AI judgement (step 31): **equivalent**, high confidence - reg_file's clamp_clean_run enforces a minimum (CLEAN_RUN_MIN_CYCLES) and the register resets to CLEAN_RUN_CYCLES (reg_file.sv:846). clean_run_target is never 0, so the ternary never selects the default.
- designer's decision (step 36): **equivalent** - reg_file clamps the register to a non-zero minimum and resets it to a non-zero default (the SPI-less build ties it to the same constant), so the zero case the edit adds is unreachable

### `pmic_top.312.AIM.250` - strike_counter is given the inverted modulator PWM, so its clean-run cycles are counted at the high-side turn-on edge instead of at the end of each pulse.

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(~Osc_sync),`
- AI judgement (step 31): **plausible**, high confidence - Inverting the PWM turns pwm_fall (strike_counter.sv:94) into the rising edge of Osc_sync. Clean-run cycles are counted a pulse-width earlier, which changes when strikes clear.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.312.AIM.258` - strike_counter's clean-run cycle counter is fed the raw asynchronous Osc_in pin instead of the synchronised modulator PWM.

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_in),`
- AI judgement (step 31): **plausible**, high confidence - The raw asynchronous Osc_in feeds pwm_sync_d and pwm_fall (strike_counter.sv:71, 94). This changes the metastability behaviour and moves the cycle boundary by the synchroniser latency.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.312.AIM.96` - strike_counter takes its clean-run cycle boundary from the masked, registered gate PWM_out instead of the synchronised modulator PWM

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(PWM_out),`
- AI judgement (step 31): **plausible**, high confidence - PWM_out is masked and registered, so its falling edge differs from Osc_sync. This moves or removes pwm_fall for the clean-run count, and so the strike clear time.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.313.AIM.206` - strike_counter counts a strike on the overcurrent window trip itself instead of on entry into S_HICCUP, as if 'a strike' were the trip rather than the hiccup it causes

- before: `.hiccup_active(hiccup_active),`
- after: `.hiccup_active(window_trip | window_trip_SS),`
- AI judgement (step 31): **plausible**, high confidence - Strikes would be counted on window_trip pulses, a different event and timing from hiccup entry. The trip pulse is level-based (fault_arbiter.sv:240-241), so it can last several clocks and add multiple strikes, which changes strike_level and latch_out.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.313.AIM.277` - strike_counter does not count a strike on a hiccup entry while the SCR already reads latched

- before: `.hiccup_active(hiccup_active),`
- after: `.hiccup_active(hiccup_active & ~latch_stat_sync_db),`
- AI judgement (step 31): **plausible**, medium confidence - The debounced latch_stat can rise on the same edge as hiccup entry. The entry strike is then missed, changing strike_level and possibly latch_out.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.313.AIM.328` - strike_counter's hiccup event also includes the hiccup_done pulse from the timer, so a strike is taken on entering the cool-down and again when it finishes

- before: `.hiccup_active(hiccup_active),`
- after: `.hiccup_active(hiccup_active | hiccup_done),`
- AI judgement (step 31): **plausible**, high confidence - hiccup_done rising makes a second hiccup_entry-like pulse, hiccup_done being a level. strike_level then increments again (strike_counter.sv:132-134), and hiccup_active_d is not involved.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.315.AIM.200` - strike_counter's clean-run streak is also broken whenever the output comparator reports the rail out of window, so 'fault-free running' is taken to need the rail in regulation as well as no overcurrent window trip.

- before: `.window_trip(window_trip),`
- after: `.window_trip(window_trip | ~PGOOD_comp_sync),`
- AI judgement (step 31): **plausible**, high confidence - clean_counter clears whenever PGOOD_comp_sync is low (strike_counter.sv:176). The clean-run streak, and so the strike clear time, changes whenever the rail is out of regulation.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.315.AIM.268` - strike_counter's clean-run streak is broken by the soft-start window trip instead of the RUN window trip

- before: `.window_trip(window_trip),`
- after: `.window_trip(window_trip_SS),`
- AI judgement (step 31): **plausible**, medium confidence - Line 315 feeds strike_counter's streak-break from window_trip_SS rather than window_trip; I did not rule out SS trips reaching a state where the streak is counted, so it is simulated.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.315.AIM.325` - strike_counter's clean-run streak is broken by either overcurrent window trip, not only the RUN window trip

- before: `.window_trip(window_trip),`
- after: `.window_trip(window_trip | window_trip_SS),`
- AI judgement (step 31): **plausible**, medium confidence - OR-ing window_trip_SS into the strike_counter input (line 315) changes the streak-break condition unless SS trips are provably masked there, which is unproven.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.315.AIM.52` - strike_counter breaks its clean-run streak on any CP comparator assertion instead of on the window trip, so 'fault-free' is taken to mean no overcurrent cycle at all

- before: `.window_trip(window_trip),`
- after: `.window_trip(CP_sync),`
- AI judgement (step 31): **plausible**, high confidence - CP_sync (line 97) asserts on any comparator cycle, not only on a window trip, so the clean-run streak breaks earlier and strike_level and latching can change.
- designer's decision (step 54): **gap** - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock

### `pmic_top.321.AIM.260` - soft_start counts its ramp cycles on the raw asynchronous Osc_in pin instead of the synchronised modulator PWM

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_in),`
- AI judgement (step 31): **plausible**, high confidence - Feeding the raw asynchronous Osc_in to soft_start (line 321) changes the timing of its step counting relative to Osc_sync (line 96), which delays it by the synchroniser, so the ramp and PWM_out timing can differ.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.321.AIM.95` - soft_start counts ramp cycles and widens the ceiling at the PWM turn-on edge instead of after each pulse has ended, so each step lands as a pulse starts

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(~Osc_sync),`
- AI judgement (step 31): **plausible**, high confidence - Inverting the pwm_sync input (line 321) moves the ramp-step counting from the pulse end to the pulse start, so max_on_counts timing changes.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.322.AIM.44` - soft_start's ramp branch is enabled by the gate-driver enable En instead of ss_active, so the ramp and clamp logic also runs through S_RUN

- before: `.ss_active(ss_active),`
- after: `.ss_active(En),`
- AI judgement (step 31): **plausible**, high confidence - En (line 275) stays high through S_RUN while ss_active does not, so the ramp and clamp logic would run during RUN and could change max_on_counts.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.325.AIM.350` - A host-written MAX_ON limit of zero falls back to the 75% default ceiling at soft_start

- before: `.max_on_limit(max_on_limit),`
- after: `.max_on_limit((max_on_limit == '0) ? ON_TIME_W'(MAX_ON_COUNTS_DEFAULT) : max_on_limit),`
- AI judgement (step 31): **plausible**, high confidence - The host can write a MAX_ON limit of 0 via reg_file, and the mutant substitutes the 75% default on line 325, changing max_on_counts and PWM_out.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.326.AIM.355` - The host-written ramp step length is capped at the default, so the soft start can be sped up but never slowed

- before: `.cycles_per_step(cycles_per_step),`
- after: `.cycles_per_step((cycles_per_step > CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)) ? CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT) : cycles_per_step),`
- AI judgement (step 31): **plausible**, high confidence - A host-written cycles_per_step above the default is clamped on line 326, so the ramp is faster than the host asked for.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.329.AIM.212` - The gate PWM gets a second pin register at the top level for glitch-free output, although pwm_mask's output is already a flop

- before: ` / pwm_mask u_pwm_mask ( .clk(clk), / .rst_n(rst_n), / .pwm_sync(Osc_sync), / .max_on_counts(max_on_counts), / .pwm_out(PWM_out) / );`
- after: `logic pwm_mask_out;   // pwm_mask's masked PWM, before the pin register / pwm_mask u_pwm_mask ( .clk(clk), / .rst_n(rst_n), / .pwm_sync(Osc_sync), / .max_on_counts(max_on_counts), / .pwm_out(pwm_mask_out) / ); / always_ff @(posedge clk or negedge rst_n) begin / if (!rst_n) begin PWM_out <= 1'b0; end / else begin PWM_out <= pwm_mask_out; end / end`
- AI judgement (step 31): **plausible**, high confidence - The extra flop on PWM_out delays the gate PWM by one clock, which is visible at the port, even though pwm_mask's output is already registered.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.331.AIM.310` - pwm_mask is held in reset while the host CONTROL enable is clear, so its masking state restarts at each host re-enable

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & spi_enable),`
- AI judgement (step 31): **plausible**, high confidence - Resetting pwm_mask whenever spi_enable is low (line 331) clears its internal state and output on host disable, which is observable at PWM_out.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.332.AIM.162` - The valley-current comparator is mistaken for a peak current limit, so pwm_mask's PWM is cut on any clock where CP_trig is high, a cycle-by-cycle limit the design does not have

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_sync & ~CP_sync),`
- AI judgement (step 31): **plausible**, high confidence - Gating the pwm_mask input with ~CP_sync (line 332) cuts PWM_out on any comparator assertion.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.332.AIM.326` - pwm_mask's modulator input is cut while the CPLD's strike latch is set, as if a latched-off board should also stop the gate PWM in logic

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_sync & ~latch_out),`
- AI judgement (step 31): **plausible**, high confidence - Masking Osc_sync with ~latch_out (line 332) forces PWM_out low once latch_out is set, a behaviour change.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.332.AIM.336` - pwm_mask's modulator input is cut while either overcurrent window trip is asserted, a cycle-by-cycle gate cut the design leaves to En.

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_sync & ~(window_trip | window_trip_SS)),`
- AI judgement (step 31): **plausible**, high confidence - Gating pwm_mask's input with the window trips (line 332) cuts PWM_out during trip cycles.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.332.AIM.357` - pwm_mask only sees the modulator PWM while the host CONTROL enable is set, adding a logic shutdown on the gate PWM for a host disable.

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_sync & spi_enable),`
- AI judgement (step 31): **plausible**, high confidence - Gating the pwm_mask input with spi_enable (line 332) forces PWM_out low on a host disable, even while En is still high.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.333.AIM.103` - In S_RUN, pwm_mask takes its on-time ceiling straight from the host's max_on_limit register instead of the ceiling soft_start ramped to and now holds

- before: `.max_on_counts(max_on_counts),`
- after: `.max_on_counts(run_active ? max_on_limit : max_on_counts),`
- AI judgement (step 31): **plausible**, medium confidence - In run_active, pwm_mask would use the host max_on_limit directly (line 333), and that can differ from the ceiling soft_start holds when the host changes the limit mid-run or the ramp has not reached it.
- designer's decision (step 55): **gap** - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high

### `pmic_top.350.AIM.107` - MISO is tri-stated outside the read-data phase, following the usual shared-bus SPI slave habit, instead of being driven low as a plain output

- before: `assign MISO = sdio_oe & sdio_out;`
- after: `assign MISO = sdio_oe ? sdio_out : 1'bz;`
- AI judgement (step 31): **plausible**, high confidence - The mutant drives MISO to high-impedance z outside S_READ (line 350), where the original drives 0, a different value at the port.
- designer's decision (step 41): **gap** - MISO driven z outside S_READ shows only in a 4-state simulator: the mutation run is Verilator (2-state), where z reads as 0; the Icarus flow's miso_xz monitor would see it, so the mutation target needs the iv_top flow too

### `pmic_top.350.AIM.138` - MISO is also cut by the unfiltered synchronised CS_n, so read data drops at once on a deselect (or a CS glitch) instead of following spi_slave's S_READ phase on the filtered chip select

- before: `assign MISO = sdio_oe & sdio_out;`
- after: `assign MISO = sdio_oe & sdio_out & ~cs_n_sync;`
- AI judgement (step 31): **plausible**, medium confidence - Gating MISO with the unfiltered cs_n_sync (line 350) drops read data earlier than the filtered CS, since the filter (line 162) delays cs_n_filt.
- designer's decision (step 40): **gap** - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length

### `pmic_top.352.AIM.129` - spi_slave's 2 ms dead-master SCK idle timeout is converted with ms_to_sw_cycles instead of ms_to_clks, so the slave, which counts clk ticks, times out after 900 clocks (18 us)

- before: `spi_slave u_spi_slave ( .clk(clk),`
- after: `spi_slave #(.SCK_IDLE_TIMEOUT_CLKS(ms_to_sw_cycles(2))) u_spi_slave ( .clk(clk),`
- AI judgement (step 31): **plausible**, high confidence - Shortening the SCK idle timeout to 900 clocks changes when the slave aborts a stalled transaction, which is visible at MISO and in register behaviour.
- designer's decision (step 42): **gap** - SCK idle timeout checked only by a pause longer than 2 ms; no transaction pauses SCK between a few microseconds and 2 ms and checks it is not aborted

### `pmic_top.354.AIM.213` - spi_slave's SCK falling edge is taken straight from the unfiltered synchronised SCK, so only the rising (sampling) edge goes through the glitch filter, as if only the sample edge needed filtering

- before: `.sck(sck_filt),`
- after: `.sck(sck_filt & sck_sync),`
- AI judgement (step 31): **plausible**, medium confidence - ANDing sck_filt with sck_sync (line 354) makes the falling edge arrive earlier, since the filter delays sck_filt, and that shifts MISO output timing.
- designer's decision (step 40): **gap** - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length

### `pmic_top.355.AIM.137` - The slave is selected straight from the unfiltered synchronised CS_n and only the deselect goes through the glitch filter, as if 'selection must be immediate'.

- before: `.cs_n(cs_n_filt),`
- after: `.cs_n(cs_n_filt & cs_n_sync),`
- AI judgement (step 31): **plausible**, medium confidence - ANDing cs_n_filt with cs_n_sync (line 355) makes the slave select earlier than the filtered CS, so SPI transaction timing changes.
- designer's decision (step 40): **gap** - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length

### `pmic_top.357.ICS.1` - u_spi_slave: .sdio_out and .sdio_oe swapped

- before: `.sdio_out(sdio_out),`
- after: `.sdio_out(sdio_oe),`
- AI judgement (step 31): **plausible**, high confidence - With the ports swapped, MISO becomes sdio_oe & sdio_oe (line 350), so read data no longer reaches the pin.
- designer's decision (step 32): **equivalent** - both ports of the swap feed only a symmetric AND or OR (supervisor g_en, MISO, pgood_gen, fault_cause convertor_running and OC bit, fault_LED Green_LED and Red_LED1), so swapping them changes nothing

### `pmic_top.362.AIM.298` - Register read data reaches spi_slave only while the host CONTROL enable is set, so reads return zero once the host has disabled the converter

- before: `.rdata(spi_rdata),`
- after: `.rdata(spi_rdata & {8{spi_enable}}),`
- AI judgement (step 31): **plausible**, high confidence - Masking rdata with spi_enable (line 362) returns zero on reads after the host clears the enable, and that is visible on MISO.
- designer's decision (step 43): **gap** - host access is untested while CONTROL.enable is clear or the strike latch is set: no register write or read-back in those states

### `pmic_top.369.AIM.225` - spi_slave's combinational rd_first is registered before reg_file as an ordinary strobe, so the read snapshot is taken one clock after the first read byte has already been loaded

- before: `reg_file u_reg_file ( .clk(clk), / .rst_n(rst_n), /  / // host access port / .addr(spi_addr), / .wr_en(spi_wr_en), / .wdata(spi_wdata), / .rdata(spi_rdata), / .rd_first(spi_rd_first),`
- after: `logic rd_first_q; / always_ff @(posedge clk or negedge rst_n) begin / if (!rst_n) rd_first_q <= 1'b0; / else        rd_first_q <= spi_rd_first; / end / reg_file u_reg_file ( .clk(clk), / .rst_n(rst_n), /  / // host access port / .addr(spi_addr), / .wr_en(spi_wr_en), / .wdata(spi_wdata), / .rdata(spi_rdata), / .rd_first(rd_first_q),`
- AI judgement (step 31): **plausible**, high confidence - Delaying rd_first by a clock moves reg_file's read snapshot after the first byte is loaded, which can change the returned timestamp or counter bytes.
- designer's decision (step 44): **gap** - multi-byte read snapshot untested: no burst read checks that every byte, at addresses outside the TIME bank too, comes from the snapshot taken at the first data byte, with the source changing during the read

### `pmic_top.374.AIM.299` - Host register writes are ignored once the CPLD's strike latch has tripped, as if a latched-off board were locked against configuration

- before: `.wr_en(spi_wr_en),`
- after: `.wr_en(spi_wr_en & ~latch_out),`
- AI judgement (step 31): **plausible**, high confidence - Blocking writes while latch_out is set (line 374) stops host configuration and CONTROL writes from taking effect.
- designer's decision (step 43): **gap** - host access is untested while CONTROL.enable is clear or the strike latch is set: no register write or read-back in those states

### `pmic_top.377.AIM.214` - reg_file's timestamp snapshot is only taken for reads that begin inside the TIME bank (0x18-0x1A), though rd_first must freeze it at the start of any read

- before: `.rd_first(spi_rd_first),`
- after: `.rd_first(spi_rd_first && (spi_addr >= 7'h18) && (spi_addr <= 7'h1A)),`
- AI judgement (step 31): **plausible**, high confidence - Limiting rd_first to reads that start in 0x18-0x1A means snapshots are not taken for other addresses, so multi-byte reads from other addresses can return different data.
- designer's decision (step 44): **gap** - multi-byte read snapshot untested: no burst read checks that every byte, at addresses outside the TIME bank too, comes from the snapshot taken at the first data byte, with the source changing during the read

### `pmic_top.378.AIM.327` - reg_file is told a read data byte has been transferred at the first-byte strobe as well as after each byte is clocked out, so the transfer is counted one byte early

- before: `.rd_byte_done(spi_rd_byte_done),`
- after: `.rd_byte_done(spi_rd_byte_done | spi_rd_first),`
- AI judgement (step 31): **plausible**, high confidence - Pulsing rd_byte_done at rd_first as well advances reg_file's byte counter one byte early, so the data returned changes.
- designer's decision (step 44): **gap** - multi-byte read snapshot untested: no burst read checks that every byte, at addresses outside the TIME bank too, comes from the snapshot taken at the first data byte, with the source changing during the read

### `pmic_top.384.AIM.183` - reg_file is told the supervisor is in S_OFF whenever the gate driver is disabled, as if 'off' meant 'not switching', so S_HICCUP is reported and treated as S_OFF

- before: `.sup_state(sup_state),`
- after: `.sup_state(En ? sup_state : S_OFF),`
- AI judgement (step 31): **plausible**, high confidence - Reporting S_OFF whenever En is low changes the STATUS state field during S_HICCUP, if En is low there, and in other disabled states.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.385.AIM.139` - reg_file's STATUS power-good bit is fed fault_LED's registered pgood_LED copy instead of PGOOD itself, so telemetry lags the changeover by a clock

- before: `.pgood(PGOOD),`
- after: `.pgood(pgood_LED),`
- AI judgement (step 31): **plausible**, high confidence - pgood_LED is a registered copy of PGOOD, so the STATUS bit lags by a clock, which can be read at the right moment.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.385.AIM.21` - reg_file's status PGOOD bit reports the synchronised output comparator instead of the qualified PGOOD

- before: `.pgood(PGOOD),`
- after: `.pgood(PGOOD_comp_sync),`
- AI judgement (step 31): **plausible**, high confidence - PGOOD_comp_sync is not the qualified PGOOD, which depends on run_active and pgood_gen's qualification, so the STATUS bit differs.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.386.AIM.140` - reg_file's SCR latch status bit ORs in the CPLD's own trip drive latch_out, as if 'latch set' meant 'either source driving it', instead of reporting the debounced physical read-back alone

- before: `.latch_state(latch_stat_sync_db),`
- after: `.latch_state(latch_stat_sync_db | latch_out),`
- AI judgement (step 31): **plausible**, high confidence - ORing latch_out into latch_state makes the STATUS bit read 1 whenever the CPLD drives the trip, even if the debounced read-back is still 0 during the debounce window.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.386.AIM.77` - reg_file's SCR latch status bit takes the synchronised but undebounced latch_stat instead of the debounced copy the supervisor acts on

- before: `.latch_state(latch_stat_sync_db),`
- after: `.latch_state(latch_stat_sync),`
- AI judgement (step 31): **plausible**, high confidence - The undebounced latch_stat_sync changes before the debounced copy, so the STATUS bit differs during the debounce window.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.386.ICS.1` - u_reg_file: .latch_state and .en_switch swapped

- before: `.latch_state(latch_stat_sync_db),`
- after: `.latch_state(en_from_switch_sync_db),`
- AI judgement (step 31): **plausible**, high confidence - The STATUS latch bit reads the enable switch level instead of the latch read-back, which is a different signal.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.387.AIM.112` - reg_file's enable-switch status bit reports the combined enable (switch AND host CONTROL enable) instead of the physical switch alone

- before: `.en_switch(en_from_switch_sync_db),`
- after: `.en_switch(en_from_switch_sync_db & spi_enable),`
- AI judgement (step 31): **plausible**, high confidence - ANDing the switch level with spi_enable makes the STATUS bit read 0 after a host disable, even with the switch on.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.387.AIM.36` - reg_file's enable-switch status bit is fed from the gate-driver enable En instead of the debounced switch level

- before: `.en_switch(en_from_switch_sync_db),`
- after: `.en_switch(En),`
- AI judgement (step 31): **plausible**, high confidence - En is not the debounced switch level: it depends on the supervisor state, the latch and faults as well, so the STATUS bit differs.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.387.AIM.64` - reg_file's enable-switch status bit is fed the undebounced synchronised switch instead of the debounced level that gates the supervisor

- before: `.en_switch(en_from_switch_sync_db),`
- after: `.en_switch(en_from_switch_sync),`
- AI judgement (step 31): **plausible**, high confidence - The undebounced synchronised switch (line 102) changes before the debounced level (line 135, 20 ms), so the STATUS bit differs during the debounce window.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.387.AIM.78` - reg_file's enable-switch status bit is fed the switch-press edge pulse en_switch_rise instead of the debounced switch level

- before: `.en_switch(en_from_switch_sync_db),`
- after: `.en_switch(en_switch_rise),`
- AI judgement (step 31): **plausible**, high confidence - A one-clock edge pulse replaces the level, so the STATUS bit reads 0 except at the press.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.388.AIM.194` - The switch-press pulse that restores the host enable is ignored while a debounced OTP or UVLO is live, as if a press should only re-enable a board that is able to start.

- before: `.en_switch_rise(en_switch_rise),`
- after: `.en_switch_rise(en_switch_rise & ~OTP_sync_db & ~UVLO_sync_db),`
- AI judgement (step 31): **plausible**, medium confidence - Suppressing the press pulse while OTP or UVLO is debounced-active (line 388) can leave spi_enable cleared if the press happens during a fault, which affects En.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.388.AIM.342` - The switch-press pulse that restores the host enable only reaches reg_file while the supervisor is in S_OFF

- before: `.en_switch_rise(en_switch_rise),`
- after: `.en_switch_rise(en_switch_rise & (sup_state == S_OFF)),`
- AI judgement (step 31): **plausible**, medium confidence - Passing the press pulse only in S_OFF can miss a press in another state, such as hiccup or SS, and so leave spi_enable cleared.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.388.AIM.369` - The switch-press pulse that restores the host enable is ignored while the SCR latch read-back is set, as if a press could not re-enable a latched board

- before: `.en_switch_rise(en_switch_rise),`
- after: `.en_switch_rise(en_switch_rise & ~latch_stat_sync_db),`
- AI judgement (step 31): **plausible**, medium confidence - Ignoring the press while the latch read-back is set (line 388) can leave the host enable cleared in a latched state, and that changes re-enable behaviour.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.388.ICS.1` - u_reg_file: .en_switch_rise and .cp_state swapped

- before: `.en_switch_rise(en_switch_rise),`
- after: `.en_switch_rise(CP_sync),`
- AI judgement (step 31): **plausible**, high confidence - CP_sync is a level that is high during overcurrent, so it triggers spurious re-enables and misses real switch presses.
- designer's decision (step 50): **gap** - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP

### `pmic_top.389.AIM.104` - The FAULT_FLAGS current-protection status bit is masked by the gate-driver enable, on the idea that the valley comparator only means something while the stage is switching

- before: `.cp_state(CP_sync),`
- after: `.cp_state(CP_sync & En),`
- AI judgement (step 31): **plausible**, high confidence - cp_state feeds the FAULT_FLAGS read at reg_file.sv:548; masking with En changes the host-visible bit whenever CP_sync is high while En is low.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.389.AIM.198` - The FAULT_FLAGS current-protection status bit is masked while the modulator PWM is high, on the idea that the valley comparator only means something during low-side conduction.

- before: `.cp_state(CP_sync),`
- after: `.cp_state(CP_sync & ~Osc_sync),`
- AI judgement (step 31): **plausible**, high confidence - Masking CP_sync with ~Osc_sync changes the FAULT_FLAGS cp bit (reg_file.sv:548) whenever the PWM is high and CP is asserted.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.389.AIM.27` - The FAULT_FLAGS register's current-protection bit reports the RUN overcurrent window trip instead of the live synchronised CP comparator

- before: `.cp_state(CP_sync),`
- after: `.cp_state(window_trip),`
- AI judgement (step 31): **plausible**, high confidence - window_trip is a windowed RUN-only signal, not the live CP_sync, so the FAULT_FLAGS bit read via SPI differs.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.390.AIM.22` - reg_file's over-temperature status bit takes the undebounced OTP flag, unlike the debounced one the supervisor acts on

- before: `.otp_state(OTP_sync_db),`
- after: `.otp_state(OTP_sync),`
- AI judgement (step 31): **plausible**, high confidence - Undebounced OTP_sync differs from OTP_sync_db during the debounce interval, visible in the FAULT_FLAGS read.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.390.AIM.227` - The FAULT_FLAGS over-temperature bit ORs in fault_cause's recorded OTP cause, making the live status flag sticky like the fault record

- before: `.otp_state(OTP_sync_db),`
- after: `.otp_state(OTP_sync_db | fault_reg[2]),`
- AI judgement (step 31): **plausible**, high confidence - fault_reg[2] stays set after OTP clears until a host read, so the OTP status bit would stay high where the original drops.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.391.AIM.367` - reg_file's live UVLO status bit is hidden while debounced over-temperature is asserted, as if OTP outranked UVLO in the status register

- before: `.uvlo_state(UVLO_sync_db),`
- after: `.uvlo_state(UVLO_sync_db & ~OTP_sync_db),`
- AI judgement (step 31): **plausible**, high confidence - UVLO status bit is hidden when OTP_sync_db is also high, visible in the FAULT_FLAGS read.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.391.AIM.63` - reg_file's UVLO status bit reports the undebounced synchronised UVLO flag instead of the debounced copy the supervisor acts on

- before: `.uvlo_state(UVLO_sync_db),`
- after: `.uvlo_state(UVLO_sync),`
- AI judgement (step 31): **plausible**, high confidence - Undebounced UVLO_sync differs from UVLO_sync_db during debounce, visible in the FAULT_FLAGS read.
- designer's decision (step 45): **gap** - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together

### `pmic_top.393.AIM.368` - DUTY_COUNT telemetry is shown only while the gate driver is enabled

- before: `.duty_count(duty_count),`
- after: `.duty_count(duty_count & {CNT_W{En}}),`
- AI judgement (step 31): **plausible**, high confidence - DUTY_COUNT read (reg_file.sv:550) becomes zero while En is low, but the original shows the stored count.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.394.AIM.362` - PREV_PERIOD telemetry is shown only while the supervisor is in S_RUN, though the measurement is meant to be readable in every state

- before: `.prev_period(prev_period),`
- after: `.prev_period((sup_state == S_RUN) ? prev_period : '0),`
- AI judgement (step 31): **plausible**, high confidence - PREV_PERIOD read (reg_file.sv:551) is zeroed outside S_RUN, which differs from the original.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.395.AIM.346` - FCOUNT_RUN telemetry is shown only while the supervisor is in S_RUN, though the RUN window count must stay readable after the converter leaves S_RUN.

- before: `.fault_count_run(fault_count_run),`
- after: `.fault_count_run(run_active ? fault_count_run : '0),`
- AI judgement (step 31): **plausible**, high confidence - FCOUNT_RUN read (reg_file.sv:552) is zeroed when run_active is low, so a count held after leaving RUN reads differently.
- designer's decision (step 37): **accepted** - fault_arbiter clears fault_count_run on the clock after the FSM leaves S_RUN, and S_SS is entered only from S_OFF or S_HICCUP where the count is already 0, so the two differ only in that single clock

### `pmic_top.396.AIM.193` - reg_file's FCOUNT_SS telemetry is gated by S_SS, mirroring the way fault_arbiter gates window_trip_SS by its own state. But the soft-start count is meant to stay frozen, and readable, through S_RUN.

- before: `.fault_count_ss(fault_count_ss),`
- after: `.fault_count_ss(ss_active ? fault_count_ss : '0),`
- AI judgement (step 31): **plausible**, high confidence - FCOUNT_SS read (reg_file.sv:553) is zeroed outside S_SS, though the count is held through S_RUN.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.399.AIM.216` - reg_file's FAULT_TIME registers are given the age of the episode (timestamp_ms minus the episode-start snapshot) instead of the episode-start time itself, reading 'timestamp of the fault' as 'time since the fault'

- before: `.fault_time(fault_time),`
- after: `.fault_time(timestamp_ms - fault_time),`
- AI judgement (step 31): **plausible**, high confidence - FTIME registers (reg_file.sv:560-562) would report timestamp minus start time, which differs whenever a fault time is recorded.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.399.AIM.234` - fault_cause's episode-start time reaches reg_file byte-reversed, so FTIME_0 at 0x1E reports the most significant byte

- before: `.fault_time(fault_time),`
- after: `.fault_time({fault_time[7:0], fault_time[15:8], fault_time[TIMESTAMP_W-1:16]}),`
- AI judgement (step 31): **plausible**, high confidence - Byte rotation of fault_time changes FTIME_0/1/2 reads for any non-symmetric timestamp.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.420.AIM.247` - pwm_stats is held in reset whenever the gate driver is disabled, so the duty and period measurements are cleared outside switching.

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & En),`
- AI judgement (step 31): **plausible**, high confidence - Holding pwm_stats in reset while En is low clears duty_count and prev_period (pwm_stats.sv:121-127), which are host-readable.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.420.AIM.282` - pwm_stats is cleared and held in reset while the CPLD's strike latch is asserted

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & ~latch_out),`
- AI judgement (step 31): **plausible**, high confidence - Clearing pwm_stats while latch_out is high zeroes the DUTY_COUNT and PREV_PERIOD telemetry.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.420.AIM.306` - pwm_stats is cleared while the host CONTROL enable is clear, as if a host-disabled converter had no measurements worth keeping

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & spi_enable),`
- AI judgement (step 31): **plausible**, high confidence - Reset while spi_enable is low zeroes the measurements, which the host can read, and the host can clear CONTROL enable.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.420.AIM.341` - pwm_stats is cleared and held in reset throughout the S_HICCUP cool-down, as if the measurements were per-start-up

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & ~hiccup_active),`
- AI judgement (step 31): **plausible**, high confidence - Reset during S_HICCUP clears duty_count and prev_period, which stay readable through hiccup in the original.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.421.AIM.108` - pwm_stats measures the synchronised modulator PWM only while the gate driver is enabled, though its block comment says it runs unconditionally because duty and period matter as much during a fault

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_sync & En),`
- AI judgement (step 31): **plausible**, high confidence - Gating the measured PWM with En stops measurement while En is low and changes the reported duty and period.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.421.AIM.261` - pwm_stats measures duty and period on the raw asynchronous Osc_in pin instead of the synchronised PWM

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_in),`
- AI judgement (step 31): **plausible**, high confidence - Raw asynchronous Osc_in changes edge timing by sync latency and can alter counts.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.421.AIM.339` - pwm_stats measures the modulator PWM only in S_SS and S_RUN, as if measurement only mattered while switching.

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_sync & (ss_active | run_active)),`
- AI judgement (step 31): **plausible**, high confidence - Measurement stops outside S_SS and S_RUN, so duty and period read differently.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.421.AIM.8` - pwm_stats measures the masked PWM_out instead of the synchronised modulator PWM

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(PWM_out),`
- AI judgement (step 31): **plausible**, high confidence - PWM_out is the mask output, which has different pulse widths and timing than Osc_sync, so duty_count differs.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.421.AIM.93` - pwm_stats measures the inverted modulator PWM, so DUTY_COUNT reports the low-side (off) time of each cycle instead of the high-side on-time

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(~Osc_sync),`
- AI judgement (step 31): **plausible**, high confidence - Inverting the PWM swaps rise and fall, so duty_count reports the off time.
- designer's decision (step 46): **gap** - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths

### `pmic_top.428.AIM.358` - fault_cause is held in reset while the debounced enable switch is off, as if switching the board off ended the fault episode

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & en_from_switch_sync_db),`
- AI judgement (step 31): **plausible**, high confidence - Resetting fault_cause while the debounced switch is off clears fault_reg and fault_time, so FAULT_CAUSE reads differ.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.429.AIM.293` - fault_cause records over-temperature only when UVLO is not also asserted, as if UVLO outranked OTP in the fault log

- before: `.otp_state(OTP_sync_db),`
- after: `.otp_state(OTP_sync_db & ~UVLO_sync_db),`
- AI judgement (step 31): **plausible**, high confidence - OTP is not logged (fault_cause.sv:205) when UVLO is also asserted, which changes the fault record.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.429.AIM.65` - fault_cause logs over-temperature from the undebounced synchronised OTP flag instead of the debounced copy the supervisor acts on

- before: `.otp_state(OTP_sync_db),`
- after: `.otp_state(OTP_sync),`
- AI judgement (step 31): **plausible**, high confidence - Undebounced OTP_sync can set the OTP bit and start the episode (fault_cause.sv:138, 205) for glitches the debounce removes.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.430.AIM.366` - fault_cause records UVLO only when over-temperature is not also asserted, as if OTP outranked UVLO in the fault log

- before: `.uvlo_state(UVLO_sync_db),`
- after: `.uvlo_state(UVLO_sync_db & ~OTP_sync_db),`
- AI judgement (step 31): **plausible**, high confidence - UVLO is not logged (fault_cause.sv:206) when OTP is also asserted, changing the fault record.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.430.AIM.49` - fault_cause logs the undebounced synchronised UVLO flag instead of the debounced copy the supervisor acts on

- before: `.uvlo_state(UVLO_sync_db),`
- after: `.uvlo_state(UVLO_sync),`
- AI judgement (step 31): **plausible**, high confidence - Undebounced UVLO_sync can log UVLO for short glitches the debounced copy filters out.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.431.AIM.74` - fault_cause infers OVP from the synchronised but undebounced SCR read-back instead of the debounced copy the supervisor and LEDs act on

- before: `.latch_state(latch_stat_sync_db),`
- after: `.latch_state(latch_stat_sync),`
- AI judgement (step 31): **plausible**, high confidence - Undebounced latch_stat_sync changes when ovp (fault_cause.sv:118) is inferred, so the OVP bit and episode start can differ.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.433.AIM.240` - fault_cause's RUN overcurrent input also takes the soft-start window trip, so a soft-start overcurrent is logged as a RUN overcurrent as well

- before: `.window_trip(window_trip),`
- after: `.window_trip(window_trip | window_trip_SS),`
- AI judgement (step 31): **equivalent**, high confidence - fault_cause only ever uses window_trip||window_trip_SS (episode_start at fault_cause.sv:140 and the OC bit at line 207), and window_trip_SS is still wired at line 434. Feeding window_trip|window_trip_SS into the first port gives the same OR.
- designer's decision (step 34): **equivalent** - the added term is already implied where the input is read: OTP only matters to the supervisor OR-ed with UVLO; hiccup_done is read only after the OTP and UVLO checks of S_HICCUP have passed; fault_cause reads window_trip only OR-ed with window_trip_SS

### `pmic_top.433.AIM.51` - fault_cause logs the overcurrent cause from the live synchronised CP comparator instead of fault_arbiter's RUN window trip, so a single valley-current excursion counts as an overcurrent fault

- before: `.window_trip(window_trip),`
- after: `.window_trip(CP_sync),`
- AI judgement (step 31): **plausible**, high confidence - Raw CP_sync would set the OC bit and start episodes on single comparator excursions, far more often than window_trip.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.433.ICS.1` - u_fault_cause: .window_trip and .window_trip_SS swapped

- before: `.window_trip(window_trip),`
- after: `.window_trip(window_trip_SS),`
- AI judgement (step 31): **plausible**, high confidence - The edit feeds window_trip_SS into the window_trip port and window_trip_SS is still wired at line 434, so the RUN window_trip is lost and a RUN overcurrent is not logged.
- designer's decision (step 32): **equivalent** - both ports of the swap feed only a symmetric AND or OR (supervisor g_en, MISO, pgood_gen, fault_cause convertor_running and OC bit, fault_LED Green_LED and Red_LED1), so swapping them changes nothing

### `pmic_top.434.AIM.47` - fault_cause's soft-start overcurrent cause is fed from the RUN window trip, so an overcurrent hiccup out of S_SS is not logged

- before: `.window_trip_SS(window_trip_SS),`
- after: `.window_trip_SS(window_trip),`
- AI judgement (step 31): **plausible**, high confidence - With window_trip_SS fed from window_trip, a soft-start window trip (window_trip_SS) is no longer seen by fault_cause, so a SS overcurrent is not logged.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.435.ICS.1` - u_fault_cause: .ss_active and .run_active swapped

- before: `.ss_active(ss_active),`
- after: `.ss_active(run_active),`
- AI judgement (step 31): **plausible**, high confidence - Both ss_active and run_active ports receive run_active, so convertor_running (fault_cause.sv:104) is false in S_SS and faults there are not captured.
- designer's decision (step 32): **equivalent** - both ports of the swap feed only a symmetric AND or OR (supervisor g_en, MISO, pgood_gen, fault_cause convertor_running and OC bit, fault_LED Green_LED and Red_LED1), so swapping them changes nothing

### `pmic_top.437.AIM.115` - fault_cause's clear-on-read also fires on spi_abort, as if any transaction that ended unvalidated also closed the fault-log read window, so a failed write wipes the fault record and its start time

- before: `.fault_reg_read_done(fault_reg_read_done),`
- after: `.fault_reg_read_done(fault_reg_read_done | spi_abort),`
- AI judgement (step 31): **plausible**, high confidence - spi_abort would clear fault_reg and fault_time (fault_cause.sv:165,199) on an aborted transaction, which the original never does.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.437.AIM.160` - fault_cause's record is also cleared by a fresh press of the enable switch, taking an 'episode' to mean one power-on run instead of one host read window

- before: `.fault_reg_read_done(fault_reg_read_done),`
- after: `.fault_reg_read_done(fault_reg_read_done | en_switch_rise),`
- AI judgement (step 31): **plausible**, high confidence - en_switch_rise would clear fault_reg and fault_time on each switch press, changing later FAULT_CAUSE reads.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.437.AIM.228` - The fault record is also cleared by a write to FAULT_CAUSE (0x1D), applying the write-1-to-clear convention to a register that is read-only and clears on read

- before: `.fault_reg_read_done(fault_reg_read_done),`
- after: `.fault_reg_read_done(fault_reg_read_done | (spi_wr_en && (spi_addr == 7'h1D))),`
- AI judgement (step 31): **plausible**, high confidence - A write to 0x1D would clear the fault record and time, which the original does not allow, if wr_en pulses for that address.
- designer's decision (step 47): **gap** - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record

### `pmic_top.453.CST.1` - 1'b0 -> 1'b1

- before: `assign MISO             = 1'b0;`
- after: `assign MISO             = 1'b1;`
- AI judgement (step 31): **equivalent**, medium confidence - Line 453 is in the g_no_telemetry else branch, which is not elaborated with the default TELEMETRY_EN=1. The enabled build drives MISO at line 350. The disabled build would be affected, so this is only medium confidence.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.454.CST.1` - 1'b1 -> 1'b0

- before: `assign spi_enable       = 1'b1;`
- after: `assign spi_enable       = 1'b0;`
- AI judgement (step 31): **equivalent**, medium confidence - Line 454 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1; the enabled build takes spi_enable from reg_file. It would change behaviour in a TELEMETRY_EN=0 build.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.455.STK.1` - trip_run stuck at all-zeros (was 'TRIP_W'(TRIP_RUN_DEFAULT)')

- before: `assign trip_run         = TRIP_W'(TRIP_RUN_DEFAULT);`
- after: `assign trip_run         = '0;`
- AI judgement (step 31): **equivalent**, medium confidence - Line 455 is in the g_no_telemetry branch, not elaborated with default TELEMETRY_EN=1; trip_run comes from reg_file instead. It would change behaviour in a TELEMETRY_EN=0 build.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.455.STK.2` - trip_run stuck at all-ones (was 'TRIP_W'(TRIP_RUN_DEFAULT)')

- before: `assign trip_run         = TRIP_W'(TRIP_RUN_DEFAULT);`
- after: `assign trip_run         = '1;`
- AI judgement (step 31): **equivalent**, medium confidence - Line 455 is in the g_no_telemetry branch, not elaborated with default TELEMETRY_EN=1; trip_run comes from reg_file instead. It would change behaviour in a TELEMETRY_EN=0 build.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.455.VNG.1` - trip_run inverted (was 'TRIP_W'(TRIP_RUN_DEFAULT)')

- before: `assign trip_run         = TRIP_W'(TRIP_RUN_DEFAULT);`
- after: `assign trip_run         = ~(TRIP_W'(TRIP_RUN_DEFAULT));`
- AI judgement (step 31): **equivalent**, high confidence - Line 455 sits in the g_no_telemetry else-branch (444-463), which is not elaborated because TELEMETRY_EN defaults to 1'b1. In that build trip_run is driven by reg_file (404).
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.456.STK.1` - trip_ss stuck at all-zeros (was 'TRIP_W'(TRIP_SS_DEFAULT)')

- before: `assign trip_ss          = TRIP_W'(TRIP_SS_DEFAULT);`
- after: `assign trip_ss          = '0;`
- AI judgement (step 31): **equivalent**, high confidence - Line 456 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.456.STK.2` - trip_ss stuck at all-ones (was 'TRIP_W'(TRIP_SS_DEFAULT)')

- before: `assign trip_ss          = TRIP_W'(TRIP_SS_DEFAULT);`
- after: `assign trip_ss          = '1;`
- AI judgement (step 31): **equivalent**, high confidence - Line 456 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.456.VNG.1` - trip_ss inverted (was 'TRIP_W'(TRIP_SS_DEFAULT)')

- before: `assign trip_ss          = TRIP_W'(TRIP_SS_DEFAULT);`
- after: `assign trip_ss          = ~(TRIP_W'(TRIP_SS_DEFAULT));`
- AI judgement (step 31): **equivalent**, high confidence - Line 456 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.457.STK.1` - max_strikes stuck at all-zeros (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)')

- before: `assign max_strikes      = STRIKE_W'(MAX_STRIKES_DEFAULT);`
- after: `assign max_strikes      = '0;`
- AI judgement (step 31): **equivalent**, high confidence - Line 457 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.457.STK.2` - max_strikes stuck at all-ones (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)')

- before: `assign max_strikes      = STRIKE_W'(MAX_STRIKES_DEFAULT);`
- after: `assign max_strikes      = '1;`
- AI judgement (step 31): **equivalent**, high confidence - Line 457 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.457.VNG.1` - max_strikes inverted (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)')

- before: `assign max_strikes      = STRIKE_W'(MAX_STRIKES_DEFAULT);`
- after: `assign max_strikes      = ~(STRIKE_W'(MAX_STRIKES_DEFAULT));`
- AI judgement (step 31): **equivalent**, high confidence - Line 457 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.458.STK.1` - max_on_limit stuck at all-zeros (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)')

- before: `assign max_on_limit     = ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);`
- after: `assign max_on_limit     = '0;`
- AI judgement (step 31): **equivalent**, high confidence - Line 458 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.458.STK.2` - max_on_limit stuck at all-ones (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)')

- before: `assign max_on_limit     = ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);`
- after: `assign max_on_limit     = '1;`
- AI judgement (step 31): **equivalent**, high confidence - Line 458 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.458.VNG.1` - max_on_limit inverted (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)')

- before: `assign max_on_limit     = ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);`
- after: `assign max_on_limit     = ~(ON_TIME_W'(MAX_ON_COUNTS_DEFAULT));`
- AI judgement (step 31): **equivalent**, high confidence - Line 458 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.459.STK.1` - hiccup_base stuck at all-zeros (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)')

- before: `assign hiccup_base      = HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS);`
- after: `assign hiccup_base      = '0;`
- AI judgement (step 31): **equivalent**, high confidence - Line 459 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.459.STK.2` - hiccup_base stuck at all-ones (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)')

- before: `assign hiccup_base      = HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS);`
- after: `assign hiccup_base      = '1;`
- AI judgement (step 31): **equivalent**, high confidence - Line 459 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.459.VNG.1` - hiccup_base inverted (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)')

- before: `assign hiccup_base      = HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS);`
- after: `assign hiccup_base      = ~(HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS));`
- AI judgement (step 31): **equivalent**, high confidence - Line 459 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.460.STK.1` - cycles_per_step stuck at all-zeros (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)')

- before: `assign cycles_per_step  = CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT);`
- after: `assign cycles_per_step  = '0;`
- AI judgement (step 31): **equivalent**, high confidence - Line 460 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.460.STK.2` - cycles_per_step stuck at all-ones (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)')

- before: `assign cycles_per_step  = CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT);`
- after: `assign cycles_per_step  = '1;`
- AI judgement (step 31): **equivalent**, high confidence - Line 460 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.460.VNG.1` - cycles_per_step inverted (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)')

- before: `assign cycles_per_step  = CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT);`
- after: `assign cycles_per_step  = ~(CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT));`
- AI judgement (step 31): **equivalent**, high confidence - Line 460 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.461.STK.1` - clean_run_target stuck at all-zeros (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)')

- before: `assign clean_run_target = CLEAN_RUN_W'(CLEAN_RUN_CYCLES);`
- after: `assign clean_run_target = '0;`
- AI judgement (step 31): **equivalent**, high confidence - Line 461 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.461.STK.2` - clean_run_target stuck at all-ones (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)')

- before: `assign clean_run_target = CLEAN_RUN_W'(CLEAN_RUN_CYCLES);`
- after: `assign clean_run_target = '1;`
- AI judgement (step 31): **equivalent**, high confidence - Line 461 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.461.VNG.1` - clean_run_target inverted (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)')

- before: `assign clean_run_target = CLEAN_RUN_W'(CLEAN_RUN_CYCLES);`
- after: `assign clean_run_target = ~(CLEAN_RUN_W'(CLEAN_RUN_CYCLES));`
- AI judgement (step 31): **equivalent**, high confidence - Line 461 is in the g_no_telemetry branch, which is not elaborated with TELEMETRY_EN=1, so the edit has no effect.
- designer's decision (step 38): **gap** - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them

### `pmic_top.471.AIM.205` - pgood_gen gets the inverted modulator PWM, so it counts its qualifying cycles at high-side turn-on (the cycle boundary fault_arbiter uses) instead of at the end of each pulse

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(~Osc_sync),`
- AI judgement (step 31): **plausible**, high confidence - Inverting the PWM shifts the cycle boundary pgood_gen counts on (line 471), which changes when PGOOD asserts.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.471.AIM.262` - pgood_gen counts qualifying switching cycles on the raw asynchronous Osc_in pin instead of the synchronised PWM

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(Osc_in),`
- AI judgement (step 31): **plausible**, high confidence - pgood_gen would count on the raw asynchronous Osc_in rather than the synchronised copy, so the counting edges and PGOOD timing change.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.471.AIM.90` - pgood_gen counts its qualifying switching cycles on falling edges of the masked gate PWM_out instead of the synchronised modulator PWM

- before: `.pwm_sync(Osc_sync),`
- after: `.pwm_sync(PWM_out),`
- AI judgement (step 31): **plausible**, high confidence - PWM_out is the masked PWM, so its pulses differ from Osc_sync when the on-time is clamped. pgood_gen's cycle counting, and so PGOOD, can change.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.472.AIM.201` - pgood_gen treats a live valley-current comparator as 'rail not good', so any CP_trig assertion in S_RUN clears the power-good qualification

- before: `.pgood_comp(PGOOD_comp_sync),`
- after: `.pgood_comp(PGOOD_comp_sync & ~CP_sync),`
- AI judgement (step 31): **plausible**, high confidence - Masking pgood_comp with ~CP_sync at line 472 can drop PGOOD whenever CP_sync is high, which is observable on PGOOD and switch_supply.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.472.AIM.301` - pgood_gen's rail-in-window input is also masked by the debounced input UVLO, as if an input-rail collapse had to drop power-good itself.

- before: `.pgood_comp(PGOOD_comp_sync),`
- after: `.pgood_comp(PGOOD_comp_sync & ~UVLO_sync_db),`
- AI judgement (step 31): **plausible**, high confidence - A debounced UVLO now clears pgood_comp at line 472, so PGOOD can drop on UVLO. The original drops PGOOD only through pgood_comp or run_active.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.472.ICS.1` - u_pgood_gen: .pgood_comp and .run_active swapped

- before: `.pgood_comp(PGOOD_comp_sync),`
- after: `.pgood_comp(run_active),`
- AI judgement (step 31): **plausible**, high confidence - pgood_comp is fed run_active instead of the rail comparator, so PGOOD stops following the real PGOOD_comp input.
- designer's decision (step 32): **equivalent** - both ports of the swap feed only a symmetric AND or OR (supervisor g_en, MISO, pgood_gen, fault_cause convertor_running and OC bit, fault_LED Green_LED and Red_LED1), so swapping them changes nothing

### `pmic_top.473.AIM.141` - pgood_gen's 'regulating' qualifier is also ANDed with the gate-driver enable, as if PGOOD had to drop with the combinational fault gating of En rather than when the supervisor leaves S_RUN

- before: `.run_active(run_active),`
- after: `.run_active(run_active & En),`
- AI judgement (step 31): **plausible**, medium confidence - run_active & En at line 473 differs from run_active whenever En is low while run_active is high. I did not read the supervisor to rule that out.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.473.AIM.18` - pgood_gen is qualified on the gate-driver enable En instead of run_active, so soft-start counts as running

- before: `.run_active(run_active),`
- after: `.run_active(En),`
- AI judgement (step 31): **plausible**, high confidence - En is high during soft start, but run_active is not. PGOOD can therefore assert during S_SS.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.473.AIM.188` - pgood_gen's 'regulating' qualifier also drops on the RUN window trip. The aim is to hand the rail back the moment an overcurrent is detected, but PGOOD should follow the supervisor's exit from S_RUN.

- before: `.run_active(run_active),`
- after: `.run_active(run_active & ~window_trip),`
- AI judgement (step 31): **plausible**, high confidence - window_trip can be high while run_active is still high, which drops PGOOD earlier than the supervisor's exit from S_RUN.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.473.AIM.202` - pgood_gen is qualified on S_RUN with no strikes outstanding, as if the housekeeping rail must not be handed to a converter still proving itself after a hiccup

- before: `.run_active(run_active),`
- after: `.run_active(run_active & (strike_level == '0)),`
- AI judgement (step 31): **plausible**, high confidence - PGOOD is now blocked while strike_level is nonzero in S_RUN, which differs from the original behaviour after a hiccup.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.473.AIM.294` - pgood_gen is qualified on S_SS as well as S_RUN, as if the rail should be handed over as soon as it is in window during soft start

- before: `.run_active(run_active),`
- after: `.run_active(run_active | ss_active),`
- AI judgement (step 31): **plausible**, high confidence - Qualifying on ss_active as well lets PGOOD assert during soft start.
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

### `pmic_top.483.AIM.210` - The timestamp prescaler is handed PRESCALE_VAL minus one, an off-by-one 'fix' made at the call site although timestamp already compares its prescaler with PRESCALE_VAL-1

- before: `timestamp u_timestamp       (`
- after: `timestamp #(.PRESCALE_VAL(PRESCALE_VAL - 1)) u_timestamp (`
- AI judgement (step 31): **plausible**, medium confidence - The edit overrides PRESCALE_VAL on the timestamp instance. That changes the timestamp rate, which is logged in fault_time and read over SPI.
- designer's decision (step 48): **gap** - the millisecond timestamp is checked only across one carry: its rate, and that it free-runs through a latch, a hiccup, a switch press and a fault-log read, are untested

### `pmic_top.485.AIM.165` - The fault-log timestamp is restarted each time the host finishes reading the fault record (fault_reg_read_done), taking the timestamp to be time since the last episode, though it must free-run from rst_n

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & ~fault_reg_read_done),`
- AI judgement (step 31): **plausible**, high confidence - Resetting the timestamp on fault_reg_read_done changes later fault_time values, which are readable over SPI.
- designer's decision (step 48): **gap** - the millisecond timestamp is checked only across one carry: its rate, and that it free-runs through a latch, a hiccup, a switch press and a fault-log read, are untested

### `pmic_top.485.AIM.248` - The fault-log timestamp is also held in reset while the CPLD's strike latch is set, as if a latched-off board had no further need of time.

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & ~latch_out),`
- AI judgement (step 31): **plausible**, high confidence - Holding the timestamp in reset while latch_out is set changes the timestamps logged after a latch-off.
- designer's decision (step 48): **gap** - the millisecond timestamp is checked only across one carry: its rate, and that it free-runs through a latch, a hiccup, a switch press and a fault-log read, are untested

### `pmic_top.485.AIM.280` - The fault-log timestamp is restarted by a fresh press of the enable switch

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & ~en_switch_rise),`
- AI judgement (step 31): **plausible**, high confidence - Resetting the timestamp on each switch-press pulse changes the logged times and what the host reads back.
- designer's decision (step 48): **gap** - the millisecond timestamp is checked only across one carry: its rate, and that it free-runs through a latch, a hiccup, a switch press and a fault-log read, are untested

### `pmic_top.485.AIM.364` - The fault-log timestamp is restarted during every hiccup cool-down, as if each hiccup began a new time base

- before: `.rst_n(rst_n),`
- after: `.rst_n(rst_n & ~hiccup_active),`
- AI judgement (step 31): **plausible**, high confidence - Resetting the timestamp during every hiccup changes the timestamp seen by the fault log and the host.
- designer's decision (step 48): **gap** - the millisecond timestamp is checked only across one carry: its rate, and that it free-runs through a latch, a hiccup, a switch press and a fault-log read, are untested

### `pmic_top.491.AIM.135` - The Red_LED1 strike blink half-period is sized in switching cycles (ms_to_sw_cycles(125)), to match the clean-run window it was chosen against. But fault_LED's blink counter counts clk ticks, so it gets 56250 clocks (about 1.1 ms) instead of 125 ms.

- before: `fault_LED u_fault_LED       (   .clk(clk),`
- after: `fault_LED #(.LED_BLINK_HALF_CLKS(ms_to_sw_cycles(125))) u_fault_LED       (   .clk(clk),`
- AI judgement (step 31): **plausible**, high confidence - The blink half-period drops from 125 ms to about 1.1 ms (56250 clocks), so Red_LED1 toggles at a different rate.
- designer's decision (step 49): **gap** - LED pins not checked at pmic_top: the strike blink period, Green_LED in soft start, Red_LED1 blinking during the hiccup and retry, Red_LED1 before the SCR read-back follows latch_out, and pgood_LED against PGOOD outside S_RUN are untested

### `pmic_top.495.ICS.1` - u_fault_LED: .latch_state and .latch_assert swapped

- before: `.latch_state(latch_stat_sync_db),`
- after: `.latch_state(latch_out),`
- AI judgement (step 31): **plausible**, high confidence - latch_state and latch_assert are swapped between latch_out and the debounced read-back, so the LED can differ whenever the two signals differ.
- designer's decision (step 32): **equivalent** - both ports of the swap feed only a symmetric AND or OR (supervisor g_en, MISO, pgood_gen, fault_cause convertor_running and OC bit, fault_LED Green_LED and Red_LED1), so swapping them changes nothing

### `pmic_top.496.AIM.68` - fault_LED's latch_assert input is fed the debounced SCR read-back instead of strike_counter's latch_out, so the CPLD's own strike latch is not shown until the SCR read-back follows

- before: `.latch_assert(latch_out),`
- after: `.latch_assert(latch_stat_sync_db),`
- AI judgement (step 31): **plausible**, high confidence - latch_assert now comes from the debounced read-back instead of latch_out, so Red_LED1 can differ when the two disagree, such as during the debounce delay.
- designer's decision (step 49): **gap** - LED pins not checked at pmic_top: the strike blink period, Green_LED in soft start, Red_LED1 blinking during the hiccup and retry, Red_LED1 before the SCR read-back follows latch_out, and pgood_LED against PGOOD outside S_RUN are untested

### `pmic_top.497.AIM.164` - fault_LED shows outstanding strikes only while the supervisor is in S_RUN, taking 'blink through the clean-run window' to mean only that, so Red_LED1 does not blink during the hiccup cool-down or the soft-start retry

- before: `.strike_level(strike_level),`
- after: `.strike_level(run_active ? strike_level : '0),`
- AI judgement (step 31): **plausible**, high confidence - strike_level is zeroed outside S_RUN, so Red_LED1 stops blinking during hiccup and soft start while strikes are outstanding.
- designer's decision (step 49): **gap** - LED pins not checked at pmic_top: the strike blink period, Green_LED in soft start, Red_LED1 blinking during the hiccup and retry, Red_LED1 before the SCR read-back follows latch_out, and pgood_LED against PGOOD outside S_RUN are untested

### `pmic_top.498.ICS.1` - u_fault_LED: .ss_active and .run_active swapped

- before: `.ss_active(ss_active),`
- after: `.ss_active(run_active),`
- AI judgement (step 31): **plausible**, high confidence - Line 498 feeds fault_LED's ss_active; Green_LED (fault_LED.sv:149) is (ss_active||run_active)&&!faulted, so with run_active in both slots Green_LED goes dark during soft-start, which is a port-visible change.
- designer's decision (step 32): **equivalent** - both ports of the swap feed only a symmetric AND or OR (supervisor g_en, MISO, pgood_gen, fault_cause convertor_running and OC bit, fault_LED Green_LED and Red_LED1), so swapping them changes nothing

### `pmic_top.499.AIM.361` - fault_LED's running input also counts soft start, so the green LED is lit during the ramp as well as in S_RUN

- before: `.run_active(run_active),`
- after: `.run_active(run_active | ss_active),`
- AI judgement (step 31): **plausible**, high confidence - Adding ss_active to the running input can light Green_LED during soft start, which the original does not.
- designer's decision (step 49): **gap** - LED pins not checked at pmic_top: the strike blink period, Green_LED in soft start, Red_LED1 blinking during the hiccup and retry, Red_LED1 before the SCR read-back follows latch_out, and pgood_LED against PGOOD outside S_RUN are untested

### `pmic_top.500.AIM.6` - fault_LED's power-good input is wired to the synchronised comparator instead of the qualified PGOOD

- before: `.pgood(PGOOD),`
- after: `.pgood(PGOOD_comp_sync),`
- AI judgement (step 31): **plausible**, high confidence - pgood_LED (fault_LED.sv:163) registers the pgood input directly. PGOOD is qualified by pgood_gen with run_active, but PGOOD_comp_sync is the raw synchronised comparator, so the two can differ, for example outside S_RUN, and pgood_LED would differ.
- designer's decision (step 49): **gap** - LED pins not checked at pmic_top: the strike blink period, Green_LED in soft start, Red_LED1 blinking during the hiccup and retry, Red_LED1 before the SCR read-back follows latch_out, and pgood_LED against PGOOD outside S_RUN are untested

### `pmic_top.526.AIM.302` - The housekeeping changeover drive is dropped whenever the CPLD's strike latch is set, as if a latched board should hand back the supply regardless of PGOOD

- before: `assign switch_supply = PGOOD;`
- after: `assign switch_supply = PGOOD & ~latch_out;`
- AI judgement (step 31): **plausible**, medium confidence - switch_supply is an output port. Masking it with ~latch_out changes it whenever latch_out is high while PGOOD is high, and I have not shown that PGOOD is always low whenever latch_out is set (for example an OVP or CPLD trip while the rail is still good).
- designer's decision (step 56): **gap** - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good

## History

| Step | When | Commit | What | Result |
|---:|---|---|---|---|
| 1 | 2026-11-27 22:54 | 3b029b7 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 29, accepted 29, rejected 0; `ai_runs/2026-11-27_write_mutants_36` |
| 2 | 2026-11-27 23:08 | 3b029b7 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 21, accepted 21, rejected 0; `ai_runs/2026-11-27_write_mutants_37` |
| 3 | 2026-11-27 23:36 | 3b029b7 | AI wrote mutants (claude-opus-5-5) | asked 20, proposed 6, accepted 6, rejected 0; `ai_runs/2026-11-27_write_mutants_38` |
| 4 | 2026-11-28 00:06 | 3b029b7 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 20, accepted 20, rejected 0; `ai_runs/2026-11-27_write_mutants_39` |
| 5 | 2026-11-28 00:21 | 3b029b7 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 13, accepted 12, rejected 1; `ai_runs/2026-11-28_write_mutants` |
| 6 | 2026-11-28 05:06 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 14, accepted 14, rejected 0; `ai_runs/2026-11-28_write_mutants_3` |
| 7 | 2026-11-28 05:15 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 11, accepted 11, rejected 0; `ai_runs/2026-11-28_write_mutants_4` |
| 8 | 2026-11-28 05:24 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 12, accepted 12, rejected 0; `ai_runs/2026-11-28_write_mutants_5` |
| 9 | 2026-11-28 05:34 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 10, accepted 10, rejected 0; `ai_runs/2026-11-28_write_mutants_6` |
| 10 | 2026-11-28 05:42 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 8, accepted 8, rejected 0; `ai_runs/2026-11-28_write_mutants_7` |
| 11 | 2026-11-28 05:50 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 14, accepted 14, rejected 0; `ai_runs/2026-11-28_write_mutants_8` |
| 12 | 2026-11-28 06:00 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 11, accepted 11, rejected 0; `ai_runs/2026-11-28_write_mutants_9` |
| 13 | 2026-11-28 06:08 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 4, accepted 3, rejected 1; `ai_runs/2026-11-28_write_mutants_10` |
| 14 | 2026-11-28 06:18 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 11, accepted 11, rejected 0; `ai_runs/2026-11-28_write_mutants_11` |
| 15 | 2026-11-28 10:20 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 11, accepted 11, rejected 0; `ai_runs/2026-11-28_write_mutants_12` |
| 16 | 2026-11-28 10:31 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 11, accepted 11, rejected 0; `ai_runs/2026-11-28_write_mutants_13` |
| 17 | 2026-11-28 10:44 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 16, accepted 15, rejected 1; `ai_runs/2026-11-28_write_mutants_14` |
| 18 | 2026-11-28 10:56 | 5948cd0 | AI wrote mutants (claude-opus-5-5) | asked 50, proposed 18, accepted 17, rejected 1; `ai_runs/2026-11-28_write_mutants_15` |
| 19 | 2026-11-30 16:13 | c2e2e8a | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 12, accepted 11, rejected 1; `ai_runs/2026-11-30_write_mutants` |
| 20 | 2026-11-30 16:16 | c2e2e8a | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 12, accepted 9, rejected 3; `ai_runs/2026-11-30_write_mutants_2` |
| 21 | 2026-11-30 16:19 | c2e2e8a | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 16, accepted 16, rejected 0; `ai_runs/2026-11-30_write_mutants_3` |
| 22 | 2026-11-30 16:22 | c2e2e8a | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 10, accepted 10, rejected 0; `ai_runs/2026-11-30_write_mutants_4` |
| 23 | 2026-11-30 16:25 | c2e2e8a | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 10, accepted 8, rejected 2; `ai_runs/2026-11-30_write_mutants_5` |
| 24 | 2026-11-30 16:28 | c2e2e8a | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 8, accepted 8, rejected 0; `ai_runs/2026-11-30_write_mutants_6` |
| 25 | 2026-11-30 16:35 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 15, accepted 15, rejected 0; `ai_runs/2026-11-30_write_mutants_7` |
| 26 | 2026-11-30 16:38 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 16, accepted 14, rejected 2; `ai_runs/2026-11-30_write_mutants_8` |
| 27 | 2026-11-30 16:41 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 10, accepted 9, rejected 1; `ai_runs/2026-11-30_write_mutants_9` |
| 28 | 2026-11-30 16:45 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 40, proposed 7, accepted 7, rejected 0; `ai_runs/2026-11-30_write_mutants_10` |
| 29 | 2026-11-30 16:48 | dd69f2e | AI wrote mutants (claude-sonnet-5-5) | asked 50, proposed 15, accepted 14, rejected 1; `ai_runs/2026-11-30_write_mutants_11` |
| 30 | 2026-11-30 19:31 | dd69f2e | mutation run - every mutant of the module | 522 mutants: 306 killed, 13 lint, 203 survived; score 61.1% |
| 31 | 2026-11-30 21:09 | dd69f2e | AI judged survivors (claude-sonnet-5-5) | 203 judged, 30 called equivalent with high confidence; `ai_runs/2026-11-30_judge_survivors` |
| 32 | 2026-11-30 21:13 | dd69f2e | designer's decision: equivalent | pmic_top.266.ICS.1, pmic_top.357.ICS.1, pmic_top.472.ICS.1, pmic_top.433.ICS.1, pmic_top.435.ICS.1, pmic_top.495.ICS.1, pmic_top.498.ICS.1 - both ports of the swap feed only a symmetric AND or OR (supervisor g_en, MISO, pgood_gen, fault_cause convertor_running and OC bit, fault_LED Green_LED and Red_LED1), so swapping them changes nothing |
| 33 | 2026-11-30 21:13 | dd69f2e | designer's decision: equivalent | pmic_top.234.CSK.1, pmic_top.236.SDL.1, pmic_top.236.CST.1 - the switch-press delay flop's reset value never matters: en_from_switch_sync_db resets to 0 and needs 20 ms to rise, so ~d & db is 0 through and after reset whatever d holds, and d reloads on the first clock |
| 34 | 2026-11-30 21:13 | dd69f2e | designer's decision: equivalent | pmic_top.269.AIM.305, pmic_top.274.AIM.315, pmic_top.274.AIM.324, pmic_top.433.AIM.240 - the added term is already implied where the input is read: OTP only matters to the supervisor OR-ed with UVLO; hiccup_done is read only after the OTP and UVLO checks of S_HICCUP have passed; fault_cause reads window_trip only OR-ed with window_trip_SS |
| 35 | 2026-11-30 21:13 | dd69f2e | designer's decision: equivalent | pmic_top.272.AIM.345, pmic_top.288.AIM.269, pmic_top.304.AIM.335 - latch_out is set one clock after hiccup entry and cleared only by rst_n; from then the supervisor goes to S_OFF and never starts, so S_SS, the arbiter's windows (already cleared outside S_SS/S_RUN) and hiccup_done are never used again while it is set |
| 36 | 2026-11-30 21:13 | dd69f2e | designer's decision: equivalent | pmic_top.289.AIM.333, pmic_top.290.AIM.349, pmic_top.302.AIM.332, pmic_top.310.AIM.317, pmic_top.311.AIM.334 - reg_file clamps the register to a non-zero minimum and resets it to a non-zero default (the SPI-less build ties it to the same constant), so the zero case the edit adds is unreachable |
| 37 | 2026-11-30 21:13 | dd69f2e | designer's decision: accepted | pmic_top.395.AIM.346 - fault_arbiter clears fault_count_run on the clock after the FSM leaves S_RUN, and S_SS is entered only from S_OFF or S_HICCUP where the count is already 0, so the two differ only in that single clock |
| 38 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.453.CST.1, pmic_top.454.CST.1, pmic_top.455.STK.1, pmic_top.455.STK.2, pmic_top.455.VNG.1, pmic_top.456.STK.1, pmic_top.456.STK.2, pmic_top.456.VNG.1, pmic_top.457.STK.1, pmic_top.457.STK.2, pmic_top.457.VNG.1, pmic_top.458.STK.1, pmic_top.458.STK.2, pmic_top.458.VNG.1, pmic_top.459.STK.1, pmic_top.459.STK.2, pmic_top.459.VNG.1, pmic_top.460.STK.1, pmic_top.460.STK.2, pmic_top.460.VNG.1, pmic_top.461.STK.1, pmic_top.461.STK.2, pmic_top.461.VNG.1 - lines in the g_no_telemetry branch are elaborated only in the SPI-less build (TELEMETRY_EN=0); the mutation run uses tb_top, the TELEMETRY_EN=1 build, so tb_top_notel must be added to pmic_top's mutation target to test them |
| 39 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.96.AIM.11, pmic_top.97.CST.1, pmic_top.98.CST.1, pmic_top.99.CST.1, pmic_top.100.CST.1, pmic_top.114.CST.1, pmic_top.140.AIM.80, pmic_top.159.CST.1, pmic_top.162.CST.1, pmic_top.165.CST.1 - synchroniser and filter reset values untested: reset is applied and released with every input at its idle level; needs a reset released with Osc_in, CP_trig, OTP_trig, UVLO_trig, latch_stat, SCK, CS_n and MOSI each in its opposite state, checking the first clocks after release |
| 40 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.159.AIM.289, pmic_top.162.AIM.238, pmic_top.162.AIM.347, pmic_top.162.AIM.348, pmic_top.165.AIM.290, pmic_top.350.AIM.138, pmic_top.354.AIM.213, pmic_top.355.AIM.137 - SPI glitch-filter timing untested at clock level: the master's SCK, CS_n and MOSI edges are many clocks apart, so a one-clock skew between the three filters or one edge bypassing its filter is not seen; needs edges placed within SPI_FILTER_CLKS of each other and glitches just under and over the filter length |
| 41 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.350.AIM.107 - MISO driven z outside S_READ shows only in a 4-state simulator: the mutation run is Verilator (2-state), where z reads as 0; the Icarus flow's miso_xz monitor would see it, so the mutation target needs the iv_top flow too |
| 42 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.352.AIM.129 - SCK idle timeout checked only by a pause longer than 2 ms; no transaction pauses SCK between a few microseconds and 2 ms and checks it is not aborted |
| 43 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.362.AIM.298, pmic_top.374.AIM.299 - host access is untested while CONTROL.enable is clear or the strike latch is set: no register write or read-back in those states |
| 44 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.369.AIM.225, pmic_top.377.AIM.214, pmic_top.378.AIM.327 - multi-byte read snapshot untested: no burst read checks that every byte, at addresses outside the TIME bank too, comes from the snapshot taken at the first data byte, with the source changing during the read |
| 45 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.384.AIM.183, pmic_top.385.AIM.139, pmic_top.385.AIM.21, pmic_top.386.AIM.140, pmic_top.386.AIM.77, pmic_top.386.ICS.1, pmic_top.387.AIM.112, pmic_top.387.AIM.36, pmic_top.387.AIM.64, pmic_top.387.AIM.78, pmic_top.389.AIM.104, pmic_top.389.AIM.198, pmic_top.389.AIM.27, pmic_top.390.AIM.22, pmic_top.390.AIM.227, pmic_top.391.AIM.367, pmic_top.391.AIM.63 - STATUS and FAULT_FLAGS bits are not compared with their sources over SPI: no read during a debounce window, in S_HICCUP, after a host disable, with the switch on but En low, with CP high while stopped, or with OTP and UVLO together |
| 46 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.393.AIM.368, pmic_top.394.AIM.362, pmic_top.396.AIM.193, pmic_top.399.AIM.216, pmic_top.399.AIM.234, pmic_top.420.AIM.247, pmic_top.420.AIM.282, pmic_top.420.AIM.306, pmic_top.420.AIM.341, pmic_top.421.AIM.108, pmic_top.421.AIM.261, pmic_top.421.AIM.339, pmic_top.421.AIM.8, pmic_top.421.AIM.93 - telemetry counters read only while running with nominal values: no read of DUTY_COUNT, PREV_PERIOD, FCOUNT_SS or FTIME in S_OFF, S_SS or S_HICCUP, after a latch or a host disable, and duty and period are not compared with the modulator's own pulse widths |
| 47 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.428.AIM.358, pmic_top.429.AIM.293, pmic_top.429.AIM.65, pmic_top.430.AIM.366, pmic_top.430.AIM.49, pmic_top.431.AIM.74, pmic_top.433.AIM.51, pmic_top.434.AIM.47, pmic_top.437.AIM.115, pmic_top.437.AIM.160, pmic_top.437.AIM.228 - fault log contents untested for: OTP and UVLO together, glitches shorter than the debounce, an overcurrent hiccup out of S_SS, a single CP excursion, and a switch off, switch press, aborted transaction or write to 0x1D that must not clear the record |
| 48 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.483.AIM.210, pmic_top.485.AIM.165, pmic_top.485.AIM.248, pmic_top.485.AIM.280, pmic_top.485.AIM.364 - the millisecond timestamp is checked only across one carry: its rate, and that it free-runs through a latch, a hiccup, a switch press and a fault-log read, are untested |
| 49 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.491.AIM.135, pmic_top.496.AIM.68, pmic_top.497.AIM.164, pmic_top.499.AIM.361, pmic_top.500.AIM.6 - LED pins not checked at pmic_top: the strike blink period, Green_LED in soft start, Red_LED1 blinking during the hiccup and retry, Red_LED1 before the SCR read-back follows latch_out, and pgood_LED against PGOOD outside S_RUN are untested |
| 50 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.136.AIM.131, pmic_top.227.EDG.1, pmic_top.242.AIM.28, pmic_top.242.AIM.304, pmic_top.242.STK.2, pmic_top.248.AIM.161, pmic_top.254.AIM.15, pmic_top.254.AIM.176, pmic_top.254.AIM.187, pmic_top.254.AIM.4, pmic_top.254.AIM.42, pmic_top.254.CTD.2, pmic_top.254.CTN.1, pmic_top.254.DLY.2, pmic_top.267.AIM.182, pmic_top.388.AIM.194, pmic_top.388.AIM.342, pmic_top.388.AIM.369, pmic_top.388.ICS.1 - the switch press restoring a host-disabled enable is never exercised: no test presses or releases the switch while CONTROL.enable is clear and checks spi_enable and En, collides a press with a host disable, or presses during a fault, a latch, S_SS or S_HICCUP |
| 51 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.263.AIM.223, pmic_top.263.AIM.224, pmic_top.264.AIM.178, pmic_top.270.AIM.222, pmic_top.270.AIM.312, pmic_top.140.AIM.105 - top-level supervisor handshakes are not checked to the clock (S_SS to S_RUN on SS_done, S_RUN to S_HICCUP on the window trip), and no soft-start overcurrent is applied on a retry ramp, on the clock the ramp completes, or with CP high at the end of the ramp; nor is latch_stat checked to follow the SCR alone |
| 52 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.287.AIM.170, pmic_top.288.AIM.356, pmic_top.289.AIM.354, pmic_top.290.AIM.181, pmic_top.293.AIM.89, pmic_top.293.AIM.94, pmic_top.294.AIM.60, pmic_top.295.AIM.177, pmic_top.295.AIM.297, pmic_top.295.AIM.45 - overcurrent window untested for: CP pulses near the sampling instant (blanking, sampling edge, synchroniser), trip thresholds above the default or trip_ss below trip_run, soft-start trips on a retry ramp, FCOUNT_SS after the ramp, and a host disable mid-window |
| 53 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.300.AIM.190, pmic_top.300.AIM.221, pmic_top.302.AIM.155, pmic_top.302.AIM.267, pmic_top.302.AIM.352, pmic_top.303.AIM.132 - hiccup cool-down length is checked only within a range: needs a clock-exact cool-down at each strike level, a host-written base above 5 ms (up to 20 ms) at the top strike level, and an overcurrent in the retry soft start |
| 54 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.307.AIM.211, pmic_top.309.AIM.159, pmic_top.309.AIM.246, pmic_top.309.AIM.359, pmic_top.311.AIM.142, pmic_top.311.AIM.263, pmic_top.312.AIM.258, pmic_top.312.AIM.96, pmic_top.312.AIM.250, pmic_top.313.AIM.206, pmic_top.313.AIM.277, pmic_top.313.AIM.328, pmic_top.315.AIM.200, pmic_top.315.AIM.268, pmic_top.315.AIM.325, pmic_top.315.AIM.52 - strike accounting untested for: the clean-run clear to the cycle, strikes kept across a switch off, host disable or switch press, a window trip lasting several clocks, the SCR read-back rising at hiccup entry, a PGOOD dip during the clean run, the clean-run cycle edge, and latch_out timing to the clock |
| 55 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.321.AIM.260, pmic_top.321.AIM.95, pmic_top.322.AIM.44, pmic_top.325.AIM.350, pmic_top.326.AIM.355, pmic_top.329.AIM.212, pmic_top.331.AIM.310, pmic_top.332.AIM.162, pmic_top.332.AIM.326, pmic_top.332.AIM.336, pmic_top.332.AIM.357, pmic_top.333.AIM.103 - ramp and gate path untested for: ramp steps against the modulator edges to the clock, MAX_ON written as 0 or changed in S_RUN, cycles_per_step above the default, PWM_out latency to the clock, and PWM_out with CP, the latch, a window trip or a host disable while En is still high |
| 56 | 2026-11-30 21:13 | dd69f2e | designer's decision: gap | pmic_top.471.AIM.205, pmic_top.471.AIM.262, pmic_top.471.AIM.90, pmic_top.472.AIM.201, pmic_top.472.AIM.301, pmic_top.473.AIM.141, pmic_top.473.AIM.18, pmic_top.473.AIM.202, pmic_top.473.AIM.294, pmic_top.473.AIM.188, pmic_top.526.AIM.302 - PGOOD qualification and drop are not checked to the cycle at pmic_top, and no test has CP, UVLO, a window trip, strikes outstanding or a latch while the rail is good in S_RUN, or checks PGOOD stays low in S_SS; switch_supply is not checked on a latch with the rail good |

A `+` after a commit: the RTL, checkers or testbenches had uncommitted changes.

## AI-written mutants (369)

| Key | Step | Category | The fault | Now | Killed by |
|---:|---:|---|---|---|---|
| 1 | 1 | other | Supervisor's latch read-back is wired to the CPLD's own trip drive latch_out instead of the debounced SCR read-back latch_stat_sync_db | killed | 3 testbench checks |
| 2 | 1 | other | Supervisor's OTP input takes the synchronised but undebounced OTP flag, bypassing input_debounce | killed | 10 testbench checks |
| 3 | 1 | other | fault_LED's UVLO indication is fed from the undebounced synchronised UVLO flag instead of the debounced copy the supervisor acts on | killed | 3 testbench checks |
| 4 | 1 | wrong_event | The switch edge detector fires on the falling edge of the debounced switch (release) instead of the rising edge (press) | survived |  |
| 5 | 1 | other | switch_supply follows the raw synchronised output comparator instead of the qualified PGOOD from pgood_gen | killed | 1 testbench checks |
| 6 | 1 | other | fault_LED's power-good input is wired to the synchronised comparator instead of the qualified PGOOD | survived |  |
| 7 | 1 | field | fault_cause's SCR read-back input is wired to the CPLD's own trip latch_out, so it can no longer tell an external latch from a strike latch | killed | 1 testbench checks |
| 8 | 1 | other | pwm_stats measures the masked PWM_out instead of the synchronised modulator PWM | survived |  |
| 9 | 1 | boundary | The enable switch debouncer gets the fault-flag asymmetric release time (assert/5, 4 ms) instead of the symmetric 20 ms | killed | 7 testbench checks |
| 10 | 1 | reset_init | The UVLO debouncer is given the enable's fail-safe-low reset value instead of fault-asserted high, so it disagrees with its high-resetting synchroniser | killed | 1 testbench checks |
| 11 | 1 | reset_init | The PWM synchroniser gets the fault inputs' fail-safe-high reset value, as if the PWM were a fault flag | survived |  |
| 12 | 1 | protocol | The SCK filter is instanced with the fault-flag debounce defaults instead of the short symmetric SPI_FILTER_CLKS | killed | 110 testbench checks |
| 13 | 1 | protocol | MISO idles high outside the read-data phase (open-drain pull-up convention) instead of held low | killed | 4 testbench checks |
| 14 | 1 | wrong_event | Supervisor's enable input takes the switch-press edge pulse en_switch_rise instead of the debounced switch level | killed | 117 testbench checks |
| 15 | 1 | sequencing | Switch-press edge detector compares the delayed debounced copy with the synchronised but undebounced switch | survived |  |
| 16 | 1 | missing_case | CP_trig goes through the fault-flag input_debounce like OTP and UVLO, though the header says fault_arbiter's rolling window is its only filter | killed | 32 testbench checks |
| 17 | 1 | sequencing | PGOOD_comp is debounced before pgood_gen, so the deassert the header requires to be immediate is delayed by the debounce release time | killed | 5 testbench checks |
| 18 | 1 | missing_case | pgood_gen is qualified on the gate-driver enable En instead of run_active, so soft-start counts as running | survived |  |
| 19 | 1 | reset_init | strike_counter's clean-run streak is gated on En instead of run_active, so it is not broken by soft-start time | killed | 2 testbench checks |
| 20 | 1 | field | Hiccup back-off is scaled by the configured strike limit max_strikes instead of the current strike_level | killed | 7 testbench checks |
| 21 | 1 | field | reg_file's status PGOOD bit reports the synchronised output comparator instead of the qualified PGOOD | survived |  |
| 22 | 1 | sequencing | reg_file's over-temperature status bit takes the undebounced OTP flag, unlike the debounced one the supervisor acts on | survived |  |
| 23 | 1 | wrong_event | reg_file's latch status bit reports the CPLD's own trip drive latch_out instead of the SCR latch read-back | killed | 1 testbench checks |
| 24 | 1 | wrong_event | fault_cause's capture gate takes the gate-driver enable En as 'running' instead of the supervisor's run_active, so a hard fault in S_RUN is never logged | killed | 4 testbench checks |
| 25 | 1 | wrong_event | fault_arbiter's run window is qualified on the gate-driver enable En instead of run_active, so soft-start samples go into the RUN window | killed | 1 testbench checks |
| 26 | 1 | other | OTP debouncer copied from the enable-switch instance above it: symmetric 20 ms qualification instead of the fault-flag default of 1 ms assert and 200 us release | killed | 11 testbench checks |
| 27 | 1 | field | The FAULT_FLAGS register's current-protection bit reports the RUN overcurrent window trip instead of the live synchronised CP comparator | survived |  |
| 28 | 1 | wrong_event | The switch-press edge detector's delayed copy is taken from the undebounced synchronised switch instead of the debounced one it is compared with | survived |  |
| 29 | 1 | wrong_event | strike_counter's clean-run streak is gated on the qualified PGOOD instead of run_active, so 'clean running' is taken to mean 'rail in regulation' | killed | 7 testbench checks |
| 30 | 2 | missing_case | Supervisor's latch_assert input is wired to the debounced SCR read-back instead of strike_counter's own trip latch_out, so the CPLD's strike latch is no longer a hard fault to the FSM | killed | nothing named in the log |
| 31 | 2 | sequencing | switch_supply is driven from the registered pgood_LED indicator copy instead of PGOOD itself, adding a clock to the changeover hand-back | killed | 1 testbench checks |
| 32 | 2 | sequencing | pgood_gen is qualified on soft_start's SS_done ('ramp finished') instead of the supervisor's run_active | killed | 2 testbench checks |
| 33 | 2 | boundary | UVLO debouncer's asymmetry is reversed (fast 200 us assert, slow 1 ms release), the usual 'trip fast, clear slow' rule misapplied where the header wants assert to be the longer qualification | killed | 9 testbench checks |
| 34 | 2 | boundary | The latch read-back debouncer is given the short symmetric SPI glitch-filter length (8 clocks) instead of the fault-flag 1 ms / 200 us qualification | killed | 2 testbench checks |
| 35 | 2 | missing_case | fault_arbiter's RUN window is enabled by the qualified PGOOD instead of run_active, so overcurrent in S_RUN is only counted while the rail is in regulation | killed | 25 testbench checks |
| 36 | 2 | field | reg_file's enable-switch status bit is fed from the gate-driver enable En instead of the debounced switch level | survived |  |
| 37 | 2 | sequencing | soft_start counts its ramp steps on falling edges of the masked PWM_out instead of the synchronised modulator PWM, so each step lands when pwm_mask truncates the pulse rather than after the pulse ends | killed | 6 testbench checks |
| 38 | 2 | other | fault_cause's latch_assert input is fed from the debounced SCR read-back instead of the CPLD's own trip latch_out, so the OVP inference (latch set with latch_assert clear) can never be true | killed | 1 testbench checks |
| 39 | 2 | wrong_event | strike_counter counts a strike on every entry into soft start (each retry, and the first power-up) instead of on each entry into S_HICCUP | killed | 25 testbench checks |
| 40 | 2 | wrong_event | fault_LED's soft-start input is wired to soft_start's SS_done ('ramp finished') instead of the supervisor's ss_active ('in S_SS') | killed | 2 testbench checks |
| 41 | 2 | missing_case | fault_cause's episode scope is wired to hiccup_active instead of ss_active, so it counts S_HICCUP as running and leaves S_SS out | killed | 1 testbench checks |
| 42 | 2 | wrong_event | The switch-press detector fires on any change of the debounced switch (press and release) instead of on the press only | survived |  |
| 43 | 2 | sequencing | The housekeeping changeover drive is gated by the gate-driver enable as well as PGOOD, so it no longer carries the same value as PGOOD | killed | 1 testbench checks |
| 44 | 2 | missing_case | soft_start's ramp branch is enabled by the gate-driver enable En instead of ss_active, so the ramp and clamp logic also runs through S_RUN | survived |  |
| 45 | 2 | missing_case | fault_arbiter's soft-start gate is wired to the gate-driver enable En, so window_trip_SS is not limited to S_SS and can assert in S_RUN from the frozen soft-start count | survived |  |
| 46 | 2 | missing_case | Supervisor's soft-start overcurrent input is wired to the RUN window trip, so the S_SS -> S_HICCUP exit is driven by a trip that fault_arbiter only raises in S_RUN | killed | 1 testbench checks |
| 47 | 2 | missing_case | fault_cause's soft-start overcurrent cause is fed from the RUN window trip, so an overcurrent hiccup out of S_SS is not logged | survived |  |
| 48 | 2 | wrong_event | soft_start holds its ramped ceiling while PGOOD is asserted instead of while the supervisor is in S_RUN, so 'running' is taken to mean 'rail qualified good' | killed | 19 testbench checks |
| 49 | 2 | field | fault_cause logs the undebounced synchronised UVLO flag instead of the debounced copy the supervisor acts on | survived |  |
| 50 | 2 | wrong_event | strike_counter counts a strike on every gate-driver shutdown (En falling, or low at reset) instead of on each entry into S_HICCUP | killed | 33 testbench checks |
| 51 | 3 | wrong_event | fault_cause logs the overcurrent cause from the live synchronised CP comparator instead of fault_arbiter's RUN window trip, so a single valley-current excursion counts as an overcurrent fault | survived |  |
| 52 | 3 | wrong_event | strike_counter breaks its clean-run streak on any CP comparator assertion instead of on the window trip, so 'fault-free' is taken to mean no overcurrent cycle at all | survived |  |
| 53 | 3 | field | fault_LED's strikes-outstanding input is wired to the configured strike limit max_strikes instead of the accumulated strike_level | killed | 1 testbench checks |
| 54 | 3 | wrong_event | fault_LED's running input takes the qualified PGOOD instead of run_active, so the green LED treats 'rail in regulation' as 'running' | killed | 2 testbench checks |
| 55 | 3 | wrong_event | fault_LED's soft-start input is wired to hiccup_active, so the green 'running' LED covers the hiccup cool-down instead of soft start | killed | 2 testbench checks |
| 56 | 3 | reset_init | soft_start's hold branch is keyed on its own SS_done ('ramp finished') instead of S_RUN, so once a ramp completes it is never reset to the floor | killed | 7 testbench checks |
| 57 | 4 | other | Supervisor's enable input takes the synchronised but undebounced switch, bypassing the 20 ms symmetric switch debouncer | killed | 33 testbench checks |
| 58 | 4 | other | Supervisor's UVLO input takes the synchronised but undebounced UVLO flag, so input-rail sags shorter than the 1 ms assert qualification shut the converter down | killed | 7 testbench checks |
| 59 | 4 | other | Supervisor's SCR latch read-back takes the synchronised but undebounced latch_stat, unlike the debounced copy the header routes to it | killed | 5 testbench checks |
| 60 | 4 | sequencing | fault_arbiter's current flag is wired to the raw CP_trig pin instead of its synchronised copy, while its cycle boundary still comes from the synchronised PWM | survived |  |
| 61 | 4 | sequencing | pwm_mask is fed the raw Osc_in pin instead of the synchronised PWM that every other block uses for the cycle | killed | nothing named in the log |
| 62 | 4 | field | reg_file's strike-level status is fed the configured strike limit max_strikes instead of the accumulated strike_level | killed | 3 testbench checks |
| 63 | 4 | other | reg_file's UVLO status bit reports the undebounced synchronised UVLO flag instead of the debounced copy the supervisor acts on | survived |  |
| 64 | 4 | other | reg_file's enable-switch status bit is fed the undebounced synchronised switch instead of the debounced level that gates the supervisor | survived |  |
| 65 | 4 | other | fault_cause logs over-temperature from the undebounced synchronised OTP flag instead of the debounced copy the supervisor acts on | survived |  |
| 66 | 4 | other | fault_LED's over-temperature indication is fed the undebounced synchronised OTP flag instead of the debounced one | killed | 3 testbench checks |
| 67 | 4 | missing_case | fault_LED's latch indication takes the CPLD's own trip latch_out instead of the SCR read-back, so an external (OVP) latch trip is not shown | killed | 2 testbench checks |
| 68 | 4 | missing_case | fault_LED's latch_assert input is fed the debounced SCR read-back instead of strike_counter's latch_out, so the CPLD's own strike latch is not shown until the SCR read-back follows | survived |  |
| 69 | 4 | protocol | The CS_n glitch filter is instanced with the fault-flag debounce defaults (1 ms high, 200 us low) instead of the short symmetric SPI_FILTER_CLKS | killed | 112 testbench checks |
| 70 | 4 | missing_case | Supervisor's S_RUN overcurrent exit is wired to the soft-start window trip window_trip_SS, so a RUN window trip never sends the FSM from S_RUN to S_HICCUP | killed | 33 testbench checks |
| 71 | 4 | other | Supervisor leaves soft start only when the ramp is done and the output comparator also reports the rail in window, as if 'soft start finished' meant 'output is up' | killed | 1 testbench checks |
| 72 | 4 | wrong_event | fault_cause's capture gate takes the qualified PGOOD as 'running' instead of run_active, so a fault in S_RUN before PGOOD has qualified, or during a rail dip, is not logged | killed | 5 testbench checks |
| 73 | 4 | field | reg_file's live TIME registers are fed fault_cause's episode-start snapshot fault_time instead of the free-running timestamp_ms | killed | 13 testbench checks |
| 74 | 4 | missing_case | fault_cause infers OVP from the synchronised but undebounced SCR read-back instead of the debounced copy the supervisor and LEDs act on | survived |  |
| 75 | 4 | reset_init | OTP debouncer is given the enable's fail-safe-low reset value, so over-temperature reads clear out of reset while its synchroniser resets high | killed | 1 testbench checks |
| 76 | 4 | boundary | The enable-switch debounce time is converted with ms_to_sw_cycles instead of ms_to_clks, so the debouncer, which counts clk ticks, gets 9000 clocks (180 us) instead of 20 ms | killed | 33 testbench checks |
| 77 | 5 | missing_case | reg_file's SCR latch status bit takes the synchronised but undebounced latch_stat instead of the debounced copy the supervisor acts on | survived |  |
| 78 | 5 | wrong_event | reg_file's enable-switch status bit is fed the switch-press edge pulse en_switch_rise instead of the debounced switch level | survived |  |
| 79 | 5 | missing_case | fault_LED's latch indication is fed the synchronised but undebounced SCR read-back instead of the debounced copy | killed | 1 testbench checks |
| 80 | 5 | reset_init | The latch read-back debouncer is given the enable's fail-safe-low reset value, so the SCR latch reads clear out of reset although its synchroniser resets high | survived |  |
| 81 | 5 | boundary | The OTP debouncer's asymmetry is reversed: 200 us to assert and 1 ms to release, the 'trip fast, clear slow' habit applied where the design wants assert to be the longer qualification | killed | 12 testbench checks |
| 82 | 5 | protocol | The MOSI glitch filter is instanced with the fault-flag debounce times (1 ms high, 200 us low) instead of the short symmetric SPI_FILTER_CLKS, so it no longer matches the SCK filter | killed | 110 testbench checks |
| 83 | 5 | other | The UVLO debouncer is copied from the enable-switch instance above it, so it gets the symmetric 20 ms switch qualification instead of the fault-flag default of 1 ms assert and 200 us release | killed | 14 testbench checks |
| 84 | 5 | other | The SCR latch read-back debouncer has its asymmetry reversed: it asserts after 200 us and releases after 1 ms, the 'trip fast, clear slow' habit applied where the fault flags want assert to be the longer qualification | killed | 4 testbench checks |
| 85 | 5 | protocol | MISO is enabled whenever the slave is selected (CS_n low), the usual 4-wire convention, instead of only during the read-data phase (S_READ) | killed | 1 testbench checks |
| 86 | 5 | wrong_event | strike_counter counts a strike when the hiccup cool-down finishes (hiccup_done) instead of when S_HICCUP is entered | killed | 10 testbench checks |
| 87 | 5 | other | The SCR latch read-back debouncer is copied from the enable-switch instance, so it gets the symmetric 20 ms switch qualification instead of the fault-flag default of 1 ms assert and 200 us release | killed | 8 testbench checks |
| 88 | 5 | other | The OTP debouncer is copied from the SPI glitch filters, so over-temperature is qualified in 8 clocks (160 ns) both ways instead of the fault-flag 1 ms assert and 200 us release | killed | 5 testbench checks |
| 89 | 6 | sequencing | fault_arbiter's valley-sample cycle boundary is taken from the masked, registered gate PWM_out instead of the synchronised modulator PWM, so each per-cycle CP sample lands one clock after the modulator's turn-on edge | survived |  |
| 90 | 6 | sequencing | pgood_gen counts its qualifying switching cycles on falling edges of the masked gate PWM_out instead of the synchronised modulator PWM | survived |  |
| 91 | 6 | missing_case | fault_cause's 'converter running' scope takes soft_start's SS_done ('ramp finished') instead of the supervisor's ss_active ('in S_SS'), so faults during the ramp are outside the episode | killed | 1 testbench checks |
| 92 | 6 | protocol | spi_slave is handed the inverted filtered SCK, as if the bus were CPOL=1 (Mode 3) instead of Mode 0, so it samples MOSI on the master's falling SCK edge and shifts MISO on the rising edge | killed | 110 testbench checks |
| 93 | 6 | field | pwm_stats measures the inverted modulator PWM, so DUTY_COUNT reports the low-side (off) time of each cycle instead of the high-side on-time | survived |  |
| 94 | 6 | wrong_event | fault_arbiter's per-cycle CP sample is taken at high-side turn-off (the falling PWM edge, near peak current) instead of at turn-on (the valley), mixing up which edge ends low-side conduction | survived |  |
| 95 | 6 | wrong_event | soft_start counts ramp cycles and widens the ceiling at the PWM turn-on edge instead of after each pulse has ended, so each step lands as a pulse starts | survived |  |
| 96 | 6 | wrong_event | strike_counter takes its clean-run cycle boundary from the masked, registered gate PWM_out instead of the synchronised modulator PWM | survived |  |
| 97 | 6 | reset_init | soft_start's hold branch covers S_HICCUP as well as S_RUN, so a hiccup does not reset the ramped ceiling and SS_done to the floor; only S_OFF does | killed | 4 testbench checks |
| 98 | 6 | other | spi_enable, the host's CONTROL run-enable for the converter, is mistaken for an SPI-interface enable and gates the slave's chip select, so a host that disables the converter is locked off the bus | killed | 8 testbench checks |
| 99 | 6 | protocol | spi_slave is handed the inverted filtered chip select, as if CS were active high, so the idle bus looks selected and a real transaction looks deselected | killed | 112 testbench checks |
| 100 | 6 | other | pwm_mask's PWM input is gated by the gate-driver enable En, adding the second logic shutdown path that the header explicitly rules out | killed | 2 testbench checks |
| 101 | 6 | boundary | hiccup_timer is given strike_level minus one, as if the strike count had not already been incremented on entry to S_HICCUP, so each cool-down is half its intended length | killed | 7 testbench checks |
| 102 | 6 | boundary | pgood_gen's qualifying delay is converted with ms_to_clks, as for the debouncers, although pgood_gen counts switching cycles, so the 9 ms qualification becomes 450000 PWM cycles (about 1 s) | killed | 5 testbench checks |
| 103 | 7 | field | In S_RUN, pwm_mask takes its on-time ceiling straight from the host's max_on_limit register instead of the ceiling soft_start ramped to and now holds | survived |  |
| 104 | 7 | missing_case | The FAULT_FLAGS current-protection status bit is masked by the gate-driver enable, on the idea that the valley comparator only means something while the stage is switching | survived |  |
| 105 | 7 | other | The CPLD's own strike trip latch_out is ORed into the SCR read-back before debouncing, as if the read-back had to follow the CPLD's drive, so the latch read-back no longer reports only the physical SCR | survived |  |
| 106 | 7 | boundary | hiccup_timer is handed strike_level plus one, as if it had to anticipate strike_counter's increment on entry to S_HICCUP, so every cool-down is one doubling longer than the strike count calls for | killed | 6 testbench checks |
| 107 | 7 | protocol | MISO is tri-stated outside the read-data phase, following the usual shared-bus SPI slave habit, instead of being driven low as a plain output | survived |  |
| 108 | 7 | missing_case | pwm_stats measures the synchronised modulator PWM only while the gate driver is enabled, though its block comment says it runs unconditionally because duty and period matter as much during a fault | survived |  |
| 109 | 7 | sequencing | The housekeeping changeover drive is held on for one extra clock after PGOOD drops, ORed with the registered pgood_LED copy as a glitch hold-off, so the hand-back is no longer immediate | killed | 1 testbench checks |
| 110 | 7 | other | fault_arbiter's current flag is qualified by the modulator PWM, as if the current comparator were only valid during high-side on-time, though it is a valley comparator sampled in low-side conduction | killed | 42 testbench checks |
| 111 | 7 | missing_case | fault_cause's 'converter running' capture scope also covers S_HICCUP, as if the hiccup cool-down were part of the operating episode | killed | 1 testbench checks |
| 112 | 7 | field | reg_file's enable-switch status bit reports the combined enable (switch AND host CONTROL enable) instead of the physical switch alone | survived |  |
| 113 | 7 | field | reg_file's SCR latch status bit shows only externally-originated latch trips, masking the read-back whenever the CPLD's own latch_out is driving, as if it were fault_cause's OVP inference | killed | 1 testbench checks |
| 114 | 8 | other | The CPLD's trip drive latch_out is released once the debounced SCR read-back shows the latch set, as if the self-holding SCR needed the drive only until it fired, instead of following strike_counter's set-only latch_assert | killed | 2 testbench checks |
| 115 | 8 | protocol | fault_cause's clear-on-read also fires on spi_abort, as if any transaction that ended unvalidated also closed the fault-log read window, so a failed write wipes the fault record and its start time | survived |  |
| 116 | 8 | protocol | reg_file's read snapshot of the timestamp is retaken after every read data byte clocked out instead of only on the first data byte of the read | killed | 2 testbench checks |
| 117 | 8 | protocol | Chip-select deassert is taken straight from the unfiltered synchronised CS_n, so only selection goes through the glitch filter, as if 'deselect must be immediate' | killed | 5 testbench checks |
| 118 | 8 | boundary | strike_counter is handed the strike limit minus one, a second off-by-one fix on top of the one strike_counter already makes by comparing with max_strikes-1 | killed | 13 testbench checks |
| 119 | 8 | other | The UVLO debouncer is copied from the SPI glitch filters, so input undervoltage qualifies in 8 clocks (160 ns) both ways instead of the fault-flag 1 ms assert and 200 us release | killed | 4 testbench checks |
| 120 | 8 | protocol | reg_file's write strobe is qualified by spi_integrity_ok, as if only validated bytes should reach the register file, though reg_file stages every data byte and validates later at commit | killed | 49 testbench checks |
| 121 | 8 | protocol | reg_file commits staged writes at the end of any write transaction (integrity_ok or txn_abort), mixing up 'transaction ended' with 'transaction validated' | killed | 4 testbench checks |
| 122 | 8 | other | reg_file's txn_abort is driven on every write-transaction end, valid or not, as if it only meant 'discard the temporaries now', so the bus-error tally also counts good transactions | killed | 2 testbench checks |
| 123 | 8 | reset_init | fault_cause's clear-on-read is also required to come from a CRC-validated transaction, as if the destructive clear needed write-style validation, though reads never produce integrity_ok | killed | 6 testbench checks |
| 124 | 8 | wrong_event | fault_cause's record is cleared when any read transaction starts (rd_first) as well as after 0x20 is read, taking 'clear on read' to mean 'clear when a read begins' | killed | 9 testbench checks |
| 125 | 8 | protocol | reg_file's 'data byte transferred' strobe also counts write data bytes, so a write that releases a byte at 0x20 counts as the host having read the fault record | killed | 2 testbench checks |
| 126 | 9 | boundary | soft_start's ramp floor is set from the wanted gate on-time MIN_GATE_ON_NS alone, without the LM5106 turn-on shrinkage, so the floor is 6 clocks instead of 12 | killed | 8 testbench checks |
| 127 | 9 | boundary | soft_start is handed cycles_per_step minus one, an off-by-one fix applied a second time on top of soft_start's own compare against cycles_per_step-1 | killed | 2 testbench checks |
| 128 | 9 | protocol | spi_slave's SCK rising edge is taken straight from the unfiltered synchronised SCK, so only the falling edge goes through the glitch filter, as if the filter were needed only on release | killed | 1 testbench checks |
| 129 | 9 | sequencing | spi_slave's 2 ms dead-master SCK idle timeout is converted with ms_to_sw_cycles instead of ms_to_clks, so the slave, which counts clk ticks, times out after 900 clocks (18 us) | survived |  |
| 130 | 9 | boundary | pgood_gen's qualifying count is set to 2**PGOOD_DELAY_W, following the package's out-of-date note that the counter saturates at all-ones, instead of PGOOD_DELAY_CYCLES | killed | 1 testbench checks |
| 131 | 9 | other | The 20 ms enable debouncer is fed the combined enable (switch AND host CONTROL enable) instead of the physical switch alone, as if 'the enable' to be debounced were the supervisor's g_en | survived |  |
| 132 | 9 | reset_init | hiccup_timer is kept armed through the soft-start retry as well as S_HICCUP, as if cool-down plus re-ramp were one episode, so hiccup_done is not cleared on leaving S_HICCUP for S_SS | survived |  |
| 133 | 9 | missing_case | fault_cause's over-temperature input is qualified by the gate-driver enable, meant as 'only faults that interrupted switching', but the supervisor drops En combinationally on OTP itself | killed | 2 testbench checks |
| 134 | 9 | boundary | The fault-log timebase prescaler is set with ms_to_sw_cycles(1) instead of the clk-based package value. The timestamp counts clk ticks, so a 'millisecond' tick comes every 450 clocks (9 us) instead of every 50000. | killed | 1 testbench checks |
| 135 | 9 | boundary | The Red_LED1 strike blink half-period is sized in switching cycles (ms_to_sw_cycles(125)), to match the clean-run window it was chosen against. But fault_LED's blink counter counts clk ticks, so it gets 56250 clocks (about 1.1 ms) instead of 125 ms. | survived |  |
| 136 | 10 | boundary | The per-strike doubling of the hiccup cool-down is also applied at the call site, so hiccup_timer gets a base already shifted by strike_level and shifts it again: each strike quadruples the interval instead of doubling it. | killed | 6 testbench checks |
| 137 | 10 | protocol | The slave is selected straight from the unfiltered synchronised CS_n and only the deselect goes through the glitch filter, as if 'selection must be immediate'. | survived |  |
| 138 | 10 | protocol | MISO is also cut by the unfiltered synchronised CS_n, so read data drops at once on a deselect (or a CS glitch) instead of following spi_slave's S_READ phase on the filtered chip select | survived |  |
| 139 | 10 | sequencing | reg_file's STATUS power-good bit is fed fault_LED's registered pgood_LED copy instead of PGOOD itself, so telemetry lags the changeover by a clock | survived |  |
| 140 | 10 | field | reg_file's SCR latch status bit ORs in the CPLD's own trip drive latch_out, as if 'latch set' meant 'either source driving it', instead of reporting the debounced physical read-back alone | survived |  |
| 141 | 10 | sequencing | pgood_gen's 'regulating' qualifier is also ANDed with the gate-driver enable, as if PGOOD had to drop with the combinational fault gating of En rather than when the supervisor leaves S_RUN | survived |  |
| 142 | 10 | boundary | strike_counter is handed the clean-run target minus one, taking the counter to count from zero to target-1, although it clears strikes when clean_counter equals the target itself | survived |  |
| 143 | 10 | field | fault_cause's episode-start snapshot is wired to its own fault_time output instead of the free-running timestamp_ms, a slip between the two adjacent TIMESTAMP_W ports, so the snapshot just reloads the cleared value | killed | 1 testbench checks |
| 144 | 11 | missing_case | Supervisor's S_RUN overcurrent exit takes the live synchronised CP comparator instead of fault_arbiter's RUN window trip, so the rolling-window duration filter is bypassed for the FSM | killed | 9 testbench checks |
| 145 | 11 | missing_case | Supervisor's soft-start overcurrent exit takes the live synchronised CP comparator instead of fault_arbiter's soft-start window trip, so the higher soft-start tolerance trip_ss is never applied | killed | 1 testbench checks |
| 146 | 11 | other | The valley-current comparator is taken as active low (open-drain fault convention) at fault_arbiter, so a low CP_trig counts as an overcurrent cycle | killed | 38 testbench checks |
| 147 | 11 | other | The UVLO comparator is read as an 'input good' signal (high when the input rail is above threshold), so its synchronised level is inverted before debouncing | killed | 116 testbench checks |
| 148 | 11 | other | The SCR latch read-back is taken as active low (the anode node pulled down when the SCR fires), so the synchronised read-back is inverted before debouncing | killed | 120 testbench checks |
| 149 | 11 | other | The over-temperature comparator is read as active low (the open-drain thermal-warning convention), so its synchronised level is inverted before debouncing | killed | 111 testbench checks |
| 150 | 11 | other | The output-rail window comparator is taken as an active-low power-fail output, so pgood_gen is handed its inverted synchronised level | killed | 5 testbench checks |
| 151 | 11 | other | The physical enable switch is treated as active low (a switch to ground with a pull-up), so its synchronised level is inverted before the 20 ms debouncer | killed | 122 testbench checks |
| 152 | 11 | boundary | fault_arbiter is handed the RUN trip threshold minus one, as if it tripped on count > trip_run, though it already compares with >= | killed | 4 testbench checks |
| 153 | 11 | reset_init | The fault-log timestamp is held in reset whenever the gate driver is disabled, reading 'time since start of convertor' as time since the converter was enabled, though the timestamp must free-run in every state and be cleared only by rst_n | killed | 5 testbench checks |
| 154 | 11 | other | Master_PWM from the modulator is taken as active low (as if it were the low-side drive command), so it is inverted before its synchroniser | killed | 28 testbench checks |
| 155 | 11 | boundary | hiccup_timer is handed hiccup_base minus one, an off-by-one 'fix' for its counter matching at the target, which shortens every cool-down by 2**strike_level clocks | survived |  |
| 156 | 11 | reset_init | fault_arbiter's soft-start scope also covers S_HICCUP, as if the cool-down and its soft-start retry were one episode, so the overcurrent windows and the CP history are not cleared during the hiccup | killed | 12 testbench checks |
| 157 | 11 | sequencing | The supervisor's switch enable is ANDed with the raw synchronised switch, following a 'switch-off must act at once' idea, so only the press is debounced and a release or bounce takes effect immediately | killed | 7 testbench checks |
| 158 | 12 | protocol | spi_slave is held in reset whenever the filtered chip select is high, meant to stop noise on a deselected bus from disturbing it, so a transaction's end at CS rise is erased before the slave can judge it | killed | 53 testbench checks |
| 159 | 12 | reset_init | strike_counter is reset whenever the debounced enable switch is off, as if cycling the switch earned a fresh set of strikes, though latch_assert must be cleared only by rst_n together with the physical SCR | survived |  |
| 160 | 12 | wrong_event | fault_cause's record is also cleared by a fresh press of the enable switch, taking an 'episode' to mean one power-on run instead of one host read window | survived |  |
| 161 | 12 | sequencing | The switch-press pulse en_switch_rise is registered, so it reaches reg_file one clock after the debounced switch rises instead of on the same clock | survived |  |
| 162 | 12 | other | The valley-current comparator is mistaken for a peak current limit, so pwm_mask's PWM is cut on any clock where CP_trig is high, a cycle-by-cycle limit the design does not have | survived |  |
| 163 | 12 | sequencing | The supervisor's hiccup exit also waits for the synchronised valley-current comparator to clear, 'do not retry into a live overcurrent', although the header says a retry always follows hiccup_done | killed | 8 testbench checks |
| 164 | 12 | missing_case | fault_LED shows outstanding strikes only while the supervisor is in S_RUN, taking 'blink through the clean-run window' to mean only that, so Red_LED1 does not blink during the hiccup cool-down or the soft-start retry | survived |  |
| 165 | 12 | reset_init | The fault-log timestamp is restarted each time the host finishes reading the fault record (fault_reg_read_done), taking the timestamp to be time since the last episode, though it must free-run from rst_n | survived |  |
| 166 | 12 | reset_init | reg_file is held in reset while the debounced enable switch is off, as if switching off were a full reset of the host configuration | killed | 44 testbench checks |
| 167 | 12 | other | The supervisor's over-temperature input ORs the undebounced synchronised OTP flag with the debounced one ('trip at once, debounce only the release'), so the 1 ms assert qualification no longer applies to the FSM | killed | 6 testbench checks |
| 168 | 12 | wrong_event | soft_start's ramp runs through the hiccup cool-down as well as S_SS, as if cool-down plus retry were one ramp period, so the ceiling keeps widening while the gate driver is off | killed | 4 testbench checks |
| 169 | 13 | other | Master_PWM goes through the short symmetric SPI glitch filter after its synchroniser, as if switch-node pickup on the modulator line needed the same 160 ns filter as SCK, so every block's cycle reference is delayed and short pulses are swallowed | killed | 3 testbench checks |
| 170 | 13 | boundary | fault_arbiter's valley-sample lookback BLANK_CLKS is sized from the LM5106 turn-on shrinkage (7 clocks, 140 ns), as if the blanking had to cover the gate driver's delay, instead of the module's 5-clock (100 ns) default | survived |  |
| 171 | 13 | other | pwm_mask's on-time ceiling has the LM5106 turn-on shrinkage added at the call site, so the gate on-time is meant to equal the ceiling, but the shrinkage is then counted twice because MIN_ON_COUNTS already includes it | killed | 18 testbench checks |
| 172 | 14 | sequencing | soft_start's ramp branch is enabled only while the ramp is unfinished (ss_active and not SS_done), as if a finished ramp no longer needed the S_SS branch, so on the last S_SS clock it falls into the reset-to-floor branch | killed | 19 testbench checks |
| 173 | 14 | boundary | fault_arbiter is handed the soft-start trip threshold minus one, as if it tripped on count > trip_ss, though it already compares with >= | killed | 1 testbench checks |
| 174 | 14 | reset_init | fault_cause is held in reset while the gate driver is disabled, so routine power-downs do not log a fault. This wipes the record on every fault shutdown, which is exactly when it must survive. | killed | 9 testbench checks |
| 175 | 14 | missing_case | fault_LED's over-temperature input is gated by 'converter running' like fault_cause's capture gate, though the LEDs show what is wrong now and must light in any state | killed | 3 testbench checks |
| 176 | 14 | missing_case | The switch-press pulse is taken as a rise of the combined enable (switch AND host CONTROL enable), so it is masked exactly when the host has disabled the converter, which is the one case the press is there to override | survived |  |
| 177 | 14 | sequencing | fault_arbiter's soft-start scope is limited to the unfinished ramp (S_SS and not SS_done), so on the last S_SS clock it sees neither state active and clears both windows and the CP history | survived |  |
| 178 | 14 | other | The supervisor holds in S_SS after the ramp is done until the live valley-current comparator is clear, treating 'do not hand over to RUN in overcurrent' as a condition of the ramp handshake | survived |  |
| 179 | 14 | protocol | reg_file's commit and discard strobes are qualified by chip select still asserted, though spi_slave raises both only after CS has risen at the end of the transaction | killed | 51 testbench checks |
| 180 | 14 | boundary | soft_start's ramp target is floored at the 75% default ceiling, from the package rule that the digital mask must stay above the analog clamp and never be the primary limiter, so a host-lowered MAX_ON limit is overridden | killed | 2 testbench checks |
| 181 | 14 | boundary | fault_arbiter's soft-start trip threshold is floored at the RUN threshold, enforcing the package note that S_SS is 'more tolerant', so a legal host write of trip_ss below trip_run is overridden | survived |  |
| 182 | 14 | sequencing | The supervisor's host enable is ORed with the switch-press pulse at the top level, so a fresh press overrides a host disable on the press clock itself. reg_file already restores spi_enable on the next clock, so the override lands a clock early. | survived |  |
| 183 |  |  | reg_file is told the supervisor is in S_OFF whenever the gate driver is disabled, as if 'off' meant 'not switching', so S_HICCUP is reported and treated as S_OFF | survived |  |
| 184 |  |  | reg_file's 'change only in S_OFF' rule, meant for three threshold registers, is applied at the top level to the whole host write strobe, so no host write lands outside S_OFF | killed | 9 testbench checks |
| 185 |  |  | soft_start is handed the host on-time limit minus the ramp floor, as if MAX_ON were the span the ramp climbs above MIN_ON_COUNTS rather than the final ceiling itself | killed | 16 testbench checks |
| 186 | 15 | missing_case | fault_LED's UVLO indication is masked unless the converter is in S_SS or S_RUN. This borrows fault_cause's 'a routine power-down asserts UVLO' capture rule, but the LEDs must show what is wrong now, in every state. | killed | 4 testbench checks |
| 187 | 15 | priority | The switch-press pulse is suppressed while the host enable is still set, as if it were only needed to lift a veto already in place. reg_file's rule that the physical switch wins a same-clock collision with a host disable is lost. | survived |  |
| 188 | 15 | sequencing | pgood_gen's 'regulating' qualifier also drops on the RUN window trip. The aim is to hand the rail back the moment an overcurrent is detected, but PGOOD should follow the supervisor's exit from S_RUN. | survived |  |
| 189 | 15 | other | The overcurrent window trips are folded into fault_LED's running indication, a second path that fault_LED's header deliberately leaves out because the supervisor's state change already turns off the green LED. | killed | 1 testbench checks |
| 190 | 15 | boundary | hiccup_timer's cool-down counter is sized from the default 5 ms base instead of the largest legal host-written base (HICCUP_BASE_MAX_CLKS), which is the sizing mistake the package warns against | survived |  |
| 191 | 15 | missing_case | fault_cause's RUN overcurrent input is wired to the soft-start window trip, so both of its overcurrent inputs carry window_trip_SS and a RUN window trip is never logged | killed | 4 testbench checks |
| 192 | 15 | field | reg_file's STRIKE_LEVEL telemetry is zeroed once the CPLD's strike latch has tripped, copying fault_LED's 'latch outranks strikes' priority into the register map. strike_counter deliberately keeps the count readable after latching. | killed | 1 testbench checks |
| 193 | 15 | field | reg_file's FCOUNT_SS telemetry is gated by S_SS, mirroring the way fault_arbiter gates window_trip_SS by its own state. But the soft-start count is meant to stay frozen, and readable, through S_RUN. | survived |  |
| 194 | 15 | missing_case | The switch-press pulse that restores the host enable is ignored while a debounced OTP or UVLO is live, as if a press should only re-enable a board that is able to start. | survived |  |
| 195 | 15 | wrong_event | UVLO is only qualified while the gate driver is enabled. This borrows the 'a routine power-down asserts UVLO' rule to ignore UVLO when not switching, so the debounced UVLO the FSM sees drops in S_OFF. | killed | 4 testbench checks |
| 196 | 15 | reset_init | fault_cause's clear-on-read is suppressed while the converter is in S_SS or S_RUN, meant to avoid wiping an episode still in progress. The record and its fault_time then survive a host read that should close the read window. | killed | 4 testbench checks |
| 197 | 16 | boundary | fault_LED's blink half-period is overridden with the full 250 ms period of the intended 4 Hz blink, so the period is mistaken for the half-period. | killed | 1 testbench checks |
| 198 | 16 | field | The FAULT_FLAGS current-protection status bit is masked while the modulator PWM is high, on the idea that the valley comparator only means something during low-side conduction. | survived |  |
| 199 | 16 | missing_case | reg_file's UVLO status bit is masked outside S_SS and S_RUN, copying fault_cause's 'a routine power-down asserts UVLO' capture rule into the live status register. | killed | 1 testbench checks |
| 200 | 16 | missing_case | strike_counter's clean-run streak is also broken whenever the output comparator reports the rail out of window, so 'fault-free running' is taken to need the rail in regulation as well as no overcurrent window trip. | survived |  |
| 201 | 16 | other | pgood_gen treats a live valley-current comparator as 'rail not good', so any CP_trig assertion in S_RUN clears the power-good qualification | survived |  |
| 202 | 16 | missing_case | pgood_gen is qualified on S_RUN with no strikes outstanding, as if the housekeeping rail must not be handed to a converter still proving itself after a hiccup | survived |  |
| 203 | 16 | other | The debounced over-temperature flag is added as a second CPLD trip source into the shared SCR latch, as if OTP were a hard fault to latch, instead of latch_out following strike_counter's latch_assert alone | killed | 30 testbench checks |
| 204 | 16 | missing_case | fault_LED's running indication is suppressed while strikes are outstanding, so Green_LED is not lit together with the blinking Red_LED1 during the clean-run window | killed | 2 testbench checks |
| 205 | 16 | wrong_event | pgood_gen gets the inverted modulator PWM, so it counts its qualifying cycles at high-side turn-on (the cycle boundary fault_arbiter uses) instead of at the end of each pulse | survived |  |
| 206 | 16 | wrong_event | strike_counter counts a strike on the overcurrent window trip itself instead of on entry into S_HICCUP, as if 'a strike' were the trip rather than the hiccup it causes | survived |  |
| 207 | 16 | sequencing | MISO is retimed through an extra clk flop 'to deglitch it', though the header says both terms are already flops and MISO is driven straight from them | killed | 2 testbench checks |
| 208 | 17 | reset_init | fault_LED is held in reset while the debounced enable switch is off, as if a switched-off board should show a dark front panel. The LEDs must show what is wrong now, in every state. | killed | 5 testbench checks |
| 209 | 17 | field | reg_file is instanced with its two magic key bytes swapped: DISABLE_KEY is set to the write-access value 0xA7 and WRITE_ACCESS_KEY to the disable value 0xD1 | killed | 45 testbench checks |
| 210 | 17 | boundary | The timestamp prescaler is handed PRESCALE_VAL minus one, an off-by-one 'fix' made at the call site although timestamp already compares its prescaler with PRESCALE_VAL-1 | survived |  |
| 211 | 17 | sequencing | latch_out is retimed through an extra output flop 'because it drives the SCR gate', though the header says it is driven straight from strike_counter's latch_assert | survived |  |
| 212 | 17 | sequencing | The gate PWM gets a second pin register at the top level for glitch-free output, although pwm_mask's output is already a flop | survived |  |
| 213 | 17 | protocol | spi_slave's SCK falling edge is taken straight from the unfiltered synchronised SCK, so only the rising (sampling) edge goes through the glitch filter, as if only the sample edge needed filtering | survived |  |
| 214 | 17 | missing_case | reg_file's timestamp snapshot is only taken for reads that begin inside the TIME bank (0x18-0x1A), though rd_first must freeze it at the start of any read | survived |  |
| 215 | 17 | boundary | The dead-master SCK idle timeout is given the 5 s host-silence watchdog interval (WD_TIMEOUT_MS) instead of its own 2 ms | killed | 2 testbench checks |
| 216 | 17 | field | reg_file's FAULT_TIME registers are given the age of the episode (timestamp_ms minus the episode-start snapshot) instead of the episode-start time itself, reading 'timestamp of the fault' as 'time since the fault' | survived |  |
| 217 | 17 | field | fault_LED's 'strikes outstanding' is taken to mean strikes remaining before the latch (max_strikes - strike_level) instead of strikes accumulated | killed | 1 testbench checks |
| 218 | 17 | other | The CPLD's trip drive latch_out is held on while the debounced SCR read-back is set, as if the gate drive had to sustain the SCR, instead of following strike_counter's latch_assert alone | killed | 7 testbench checks |
| 219 | 17 | missing_case | The supervisor ignores input undervoltage during soft start, as if input-rail sag from the start-up inrush were expected and had to be blanked | killed | nothing named in the log |
| 220 | 17 | protocol | Host write data is bit-reversed before reg_file, as if spi_slave assembled bytes LSB-first, though the bus is MSB-first | killed | 45 testbench checks |
| 221 | 17 | sequencing | The hiccup_done handshake from hiccup_timer is registered once more at the top level before the supervisor, so the cool-down end is acted on one clock late | survived |  |
| 222 | 17 | priority | A completed ramp outranks a soft-start overcurrent trip: window_trip_SS is masked by SS_done at the supervisor, so a same-clock trip hands over to S_RUN instead of hiccuping | survived |  |
| 223 | 18 | sequencing | soft_start's SS_done handshake is registered once more at the top level before the supervisor, so the end of the ramp is acted on one clock late | survived |  |
| 224 | 18 | sequencing | fault_arbiter's RUN window trip is retimed through a flop before the supervisor to break the counter-compare path, so the S_RUN to S_HICCUP exit lands one clock after the trip | survived |  |
| 225 | 18 | sequencing | spi_slave's combinational rd_first is registered before reg_file as an ordinary strobe, so the read snapshot is taken one clock after the first read byte has already been loaded | survived |  |
| 226 | 18 | field | FAULT_CAUSE is read through a priority encoder that keeps only the highest set cause bit, from reading 'priority is encoded in bit position' as 'report the top cause only', though the record is a one-hot OR accumulation | killed | 1 testbench checks |
| 227 | 18 | field | The FAULT_FLAGS over-temperature bit ORs in fault_cause's recorded OTP cause, making the live status flag sticky like the fault record | survived |  |
| 228 | 18 | field | The fault record is also cleared by a write to FAULT_CAUSE (0x1D), applying the write-1-to-clear convention to a register that is read-only and clears on read | survived |  |
| 229 | 18 | missing_case | The supervisor ignores over-temperature during S_HICCUP, on the idea that the cool-down already holds the gate off and the retry will catch it | killed | 1 testbench checks |
| 230 | 18 | boundary | pgood_gen's qualifying count is given the delay in milliseconds (PGOOD_DELAY_MS = 9) where it expects switching cycles, so a unit conversion is left out | killed | 3 testbench checks |
| 231 | 18 | boundary | soft_start's ramp floor is given the summed floor in nanoseconds (240) without ns_to_clks, so a value in ns is used as a clk count | killed | 17 testbench checks |
| 232 | 18 | protocol | Register read data is bit-reversed before spi_slave, as if the slave shifted MISO out LSB-first, though the bus is MSB-first | killed | 70 testbench checks |
| 233 | 18 | field | The free-running timestamp reaches reg_file with its three bytes in reverse order, so TIME_0 at 0x18 holds the most significant byte instead of the least | killed | 1 testbench checks |
| 234 | 18 | field | fault_cause's episode-start time reaches reg_file byte-reversed, so FTIME_0 at 0x1E reports the most significant byte | survived |  |
| 235 | 18 | field | The one-hot fault-cause record is wired to reg_file bit-reversed, as if bit 0 were the highest-priority cause, so OC appears in the OVP position and OVP in the OC position | killed | 6 testbench checks |
| 236 | 18 | boundary | strike_counter is given the strike limit plus one, as if MAX_STRIKES counted the hiccups allowed before the latching strike rather than the latching strike itself | killed | 5 testbench checks |
| 237 | 18 | sequencing | run_active is retimed through a flop before pgood_gen to break the supervisor-to-PGOOD path, so the power-good qualifier lags the FSM by a clock | killed | 2 testbench checks |
| 238 | 18 | protocol | The CS_n glitch filter is given half the SPI filter length, as if chip select only had to beat the first SCK edge, against the header's rule that all three SPI filters carry identical parameters | survived |  |
| 239 | 18 | other | The per-strike doubling meant for the hiccup cool-down is also applied to soft_start's ramp rate, so each strike doubles the switching cycles held at every ceiling step of the retry ramp | killed | 2 testbench checks |
| 240 | 19 | missing_case | fault_cause's RUN overcurrent input also takes the soft-start window trip, so a soft-start overcurrent is logged as a RUN overcurrent as well | survived |  |
| 241 | 19 | missing_case | The supervisor ignores input undervoltage while in S_RUN, on the idea that a running converter rides through input sag | killed | 6 testbench checks |
| 242 | 19 | missing_case | The supervisor ignores over-temperature while in S_RUN and acts on it only in the other states | killed | 4 testbench checks |
| 243 | 19 | boundary | The enable switch debouncer releases after 2 ms instead of the symmetric 20 ms, while it still asserts after 20 ms. | killed | 7 testbench checks |
| 244 | 19 | missing_case | The supervisor ignores debounced over-temperature while in S_SS, so the rule is applied in every state except soft start. | killed | 1 testbench checks |
| 245 | 19 | missing_case | The supervisor ignores debounced UVLO during the S_HICCUP cool-down, as if the gate were already off and UVLO did not matter there. | killed | 2 testbench checks |
| 246 | 19 | reset_init | strike_counter is also reset while the host CONTROL enable is clear, as if a host disable earned a fresh set of strikes. | survived |  |
| 247 | 19 | reset_init | pwm_stats is held in reset whenever the gate driver is disabled, so the duty and period measurements are cleared outside switching. | survived |  |
| 248 | 19 | reset_init | The fault-log timestamp is also held in reset while the CPLD's strike latch is set, as if a latched-off board had no further need of time. | survived |  |
| 249 | 19 | reset_init | The fault record is cleared and held while the CPLD's strike latch is set, as if latching ended the fault episode. | killed | 1 testbench checks |
| 250 | 19 | wrong_event | strike_counter is given the inverted modulator PWM, so its clean-run cycles are counted at the high-side turn-on edge instead of at the end of each pulse. | survived |  |
| 251 | 20 | missing_case | The supervisor acts on the RUN overcurrent window trip only while PGOOD is qualified. | killed | 21 testbench checks |
| 252 | 20 | missing_case | The supervisor ignores debounced over-temperature while in S_OFF, so the start-up check against OTP is lost. | killed | 2 testbench checks |
| 253 | 20 | missing_case | The supervisor ignores debounced UVLO while in S_OFF, so an undervoltaged input no longer blocks start-up. | killed | 1 testbench checks |
| 254 | 20 | missing_case | fault_arbiter's RUN window also samples during S_SS, so soft-start valley overcurrent cycles also go into the RUN window. | killed | 1 testbench checks |
| 255 | 20 | boundary | The enable switch debouncer asserts after 2 ms while it still releases after 20 ms. | killed | 8 testbench checks |
| 256 | 20 | missing_case | Host register writes are only accepted while the host CONTROL enable is set, so a host that disabled the converter cannot write any register. | killed | 4 testbench checks |
| 257 | 20 | wrong_event | soft_start's 'running' hold input is fed ss_active instead of run_active, so the ramped ceiling is not held in S_RUN. | killed | 19 testbench checks |
| 258 | 20 | protocol | strike_counter's clean-run cycle counter is fed the raw asynchronous Osc_in pin instead of the synchronised modulator PWM. | survived |  |
| 259 | 20 | protocol | spi_slave is given inverted MOSI, as if the data line were active low. | killed | 111 testbench checks |
| 260 | 21 | other | soft_start counts its ramp cycles on the raw asynchronous Osc_in pin instead of the synchronised modulator PWM | survived |  |
| 261 | 21 | other | pwm_stats measures duty and period on the raw asynchronous Osc_in pin instead of the synchronised PWM | survived |  |
| 262 | 21 | other | pgood_gen counts qualifying switching cycles on the raw asynchronous Osc_in pin instead of the synchronised PWM | survived |  |
| 263 | 21 | boundary | strike_counter is handed the clean-run target plus one, so the clean-run streak needs one more cycle than the host configured | survived |  |
| 264 | 21 | boundary | fault_arbiter is handed the RUN trip threshold plus one, so the RUN window needs one more overcurrent cycle than the host configured | killed | 2 testbench checks |
| 265 | 21 | boundary | fault_arbiter is handed the soft-start trip threshold plus one, so soft start tolerates one more overcurrent cycle than configured | killed | 1 testbench checks |
| 266 | 21 | boundary | soft_start is handed cycles_per_step plus one, so every ramp step holds one extra switching cycle | killed | 2 testbench checks |
| 267 | 21 | boundary | hiccup_timer is handed the host cool-down base plus one clock | survived |  |
| 268 | 21 | wrong_event | strike_counter's clean-run streak is broken by the soft-start window trip instead of the RUN window trip | survived |  |
| 269 | 21 | reset_init | fault_arbiter is held in reset while the CPLD's strike latch is set | survived |  |
| 270 | 21 | reset_init | reg_file is reset whenever the CPLD's strike latch is set, as if a latch-off were a full reset | killed | 2 testbench checks |
| 271 | 21 | protocol | Register read data reaches spi_slave with its nibbles swapped | killed | 79 testbench checks |
| 272 | 21 | protocol | Host write data reaches reg_file with its nibbles swapped | killed | 48 testbench checks |
| 273 | 21 | reset_init | fault_LED is held in reset while the CPLD's strike latch is set, as if latching ended the indication | killed | 1 testbench checks |
| 274 | 21 | reset_init | reg_file is held in reset while debounced input UVLO is asserted, as if a brown-out wiped host configuration | killed | 1 testbench checks |
| 275 | 21 | reset_init | fault_cause is held in reset while debounced UVLO is asserted, as if an input collapse invalidated the fault log | killed | 2 testbench checks |
| 276 | 22 | missing_case | Supervisor ignores the SCR latch read-back while in S_SS, as if the start-up inrush could not be a latched state | killed | 1 testbench checks |
| 277 | 22 | missing_case | strike_counter does not count a strike on a hiccup entry while the SCR already reads latched | survived |  |
| 278 | 22 | wrong_event | strike_counter takes its strike event from entry into S_RUN (run_active) instead of entry into S_HICCUP | killed | 26 testbench checks |
| 279 | 22 | reset_init | pwm_mask is held in reset whenever the gate driver is disabled, so its state restarts at every enable | killed | 2 testbench checks |
| 280 | 22 | reset_init | The fault-log timestamp is restarted by a fresh press of the enable switch | survived |  |
| 281 | 22 | boundary | The OTP debouncer is made symmetric at 1 ms, so its release takes 1 ms instead of the fault-flag 200 us | killed | 4 testbench checks |
| 282 | 22 | reset_init | pwm_stats is cleared and held in reset while the CPLD's strike latch is asserted | survived |  |
| 283 | 22 | reset_init | strike_counter is cleared whenever debounced over-temperature is asserted, as if an OTP shutdown earned a fresh set of strikes | killed | 1 testbench checks |
| 284 | 22 | reset_init | fault_cause is held in reset while debounced over-temperature is asserted, as if a thermal shutdown invalidated the log | killed | 3 testbench checks |
| 285 | 22 | missing_case | fault_arbiter only sees the valley-current comparator while PGOOD is qualified, as if overcurrent only mattered with the rail in regulation | killed | 38 testbench checks |
| 286 | 23 | missing_case | reg_file's commit of a validated write is qualified by the host CONTROL enable, so staged writes are discarded while the host has disabled the converter | killed | 4 testbench checks |
| 287 | 23 | reset_init | spi_slave is held in reset while the CPLD's strike latch is set, as if a latched-off board needed no host link | killed | 6 testbench checks |
| 288 | 23 | reset_init | hiccup_timer is held in reset whenever the gate driver is disabled, forgetting that En is low throughout the hiccup cool-down it times | killed | 53 testbench checks |
| 289 | 23 | protocol | The SCK glitch filter releases one clock later than it asserts, so the filtered falling SCK edge is delayed one clock relative to the rising edge and to MOSI. | survived |  |
| 290 | 23 | protocol | The MOSI glitch filter asserts one clock later than it releases, so rising data bits are delayed one clock more than falling ones relative to the filtered SCK. | survived |  |
| 291 | 23 | reset_init | strike_counter is cleared whenever debounced input UVLO is asserted, as if an input collapse earned a fresh set of strikes. | killed | 1 testbench checks |
| 292 | 23 | priority | fault_LED shows input undervoltage only when no over-temperature is present, so over-temperature outranks UVLO on the indicators | killed | 2 testbench checks |
| 293 | 23 | priority | fault_cause records over-temperature only when UVLO is not also asserted, as if UVLO outranked OTP in the fault log | survived |  |
| 294 | 24 | wrong_event | pgood_gen is qualified on S_SS as well as S_RUN, as if the rail should be handed over as soon as it is in window during soft start | survived |  |
| 295 | 24 | missing_case | Supervisor ignores the SCR latch read-back while in S_OFF, so a latched SCR no longer blocks the start-up check | killed | 1 testbench checks |
| 296 | 24 | missing_case | Supervisor ignores the SCR latch read-back while in S_RUN, so an external latch (OVP) does not move the FSM out of S_RUN | killed | 2 testbench checks |
| 297 | 24 | missing_case | fault_arbiter's soft-start window is only armed on the first start (no strikes outstanding), forgetting the retry ramps after a hiccup | survived |  |
| 298 | 24 | missing_case | Register read data reaches spi_slave only while the host CONTROL enable is set, so reads return zero once the host has disabled the converter | survived |  |
| 299 | 24 | missing_case | Host register writes are ignored once the CPLD's strike latch has tripped, as if a latched-off board were locked against configuration | survived |  |
| 300 | 24 | priority | The host CONTROL disable is ignored while the supervisor is in S_RUN and only honoured in the other states, as if a running converter should not be stopped by the host. | killed | 3 testbench checks |
| 301 | 24 | missing_case | pgood_gen's rail-in-window input is also masked by the debounced input UVLO, as if an input-rail collapse had to drop power-good itself. | survived |  |
| 302 |  |  | The housekeeping changeover drive is dropped whenever the CPLD's strike latch is set, as if a latched board should hand back the supply regardless of PGOOD | survived |  |
| 303 |  |  | pgood_gen's 'regulating' qualifier also holds through the hiccup cool-down, as if the rail were still good while cooling | killed | 2 testbench checks |
| 304 |  |  | The switch-press edge detector's delayed copy only updates while the host CONTROL enable is set, so it goes stale while the host has disabled the converter | survived |  |
| 305 |  |  | Over-temperature is masked at the supervisor whenever debounced UVLO is also asserted, as if UVLO outranked OTP | survived |  |
| 306 |  |  | pwm_stats is cleared while the host CONTROL enable is clear, as if a host-disabled converter had no measurements worth keeping | survived |  |
| 307 |  |  | fault_cause's record and episode time are cleared whenever the host CONTROL enable is clear | killed | 1 testbench checks |
| 308 |  |  | fault_LED is held in reset while the host CONTROL enable is clear, so the indicators go dark on a host disable | killed | 1 testbench checks |
| 309 |  |  | The fault-log timestamp restarts whenever the host CONTROL enable is clear, though it must free-run from rst_n | killed | 5 testbench checks |
| 310 |  |  | pwm_mask is held in reset while the host CONTROL enable is clear, so its masking state restarts at each host re-enable | survived |  |
| 311 | 25 | missing_case | Supervisor ignores the SCR latch read-back while in S_HICCUP, as if the cool-down already holds everything off | killed | nothing named in the log |
| 312 | 25 | missing_case | Soft-start overcurrent trip is honoured only on the first start (no strikes outstanding), forgetting retry ramps after a hiccup | survived |  |
| 313 | 25 | missing_case | Host CONTROL disable is ignored while the supervisor is in soft start and honoured in other states | killed | 1 testbench checks |
| 314 | 25 | wrong_event | hiccup_timer is armed by the soft-start state instead of the hiccup state | killed | 53 testbench checks |
| 315 | 25 | sequencing | The hiccup exit waits for debounced over-temperature to clear as well as the cool-down timer | survived |  |
| 316 | 25 | missing_case | The physical enable switch being turned off is ignored during the hiccup cool-down | killed | 2 testbench checks |
| 317 | 25 | boundary | A host-written strike limit of zero is silently raised to one at the strike_counter | survived |  |
| 318 | 25 | boundary | pwm_mask is handed the on-time ceiling minus one clock, an off-by-one in the ceiling that caps the gate pulse. | killed | 13 testbench checks |
| 319 | 25 | boundary | soft_start is given the host MAX_ON limit minus one, so the final ramp ceiling falls one clock short of the host-written limit. | killed | 13 testbench checks |
| 320 | 25 | other | pwm_mask is handed the inverted modulator PWM, as if the gate command were active low | killed | 28 testbench checks |
| 321 | 25 | missing_case | pwm_mask only sees the modulator PWM in S_RUN, as if the mask were only needed once running, so soft start passes no gate pulses | killed | 6 testbench checks |
| 322 | 25 | missing_case | The physical enable switch being turned off is ignored while the supervisor is in S_RUN | killed | 3 testbench checks |
| 323 | 25 | missing_case | A host CONTROL disable is ignored while the supervisor is in the S_HICCUP cool-down | killed | 1 testbench checks |
| 324 | 25 | sequencing | The hiccup exit also waits for debounced UVLO to clear as well as the cool-down timer | survived |  |
| 325 | 25 | missing_case | strike_counter's clean-run streak is broken by either overcurrent window trip, not only the RUN window trip | survived |  |
| 326 | 26 | other | pwm_mask's modulator input is cut while the CPLD's strike latch is set, as if a latched-off board should also stop the gate PWM in logic | survived |  |
| 327 | 26 | sequencing | reg_file is told a read data byte has been transferred at the first-byte strobe as well as after each byte is clocked out, so the transfer is counted one byte early | survived |  |
| 328 | 26 | wrong_event | strike_counter's hiccup event also includes the hiccup_done pulse from the timer, so a strike is taken on entering the cool-down and again when it finishes | survived |  |
| 329 | 26 | missing_case | The host CONTROL disable is ignored while the supervisor is in S_OFF, so it no longer blocks start-up | killed | 2 testbench checks |
| 330 | 26 | missing_case | The physical enable switch being turned off is ignored during soft start and honoured in the other states | killed | 2 testbench checks |
| 331 | 26 | missing_case | The RUN overcurrent window trip is honoured only when no strikes are outstanding, forgetting retries after a hiccup | killed | 8 testbench checks |
| 332 | 26 | boundary | A host-written hiccup base of zero falls back to the 5 ms default at hiccup_timer | survived |  |
| 333 | 26 | boundary | A host-written RUN trip threshold of zero is raised to one at fault_arbiter | survived |  |
| 334 | 26 | boundary | A host-written clean-run target of zero falls back to the default CLEAN_RUN_CYCLES at strike_counter | survived |  |
| 335 | 26 | missing_case | hiccup_timer sees a zero strike level once the CPLD strike latch is set, as if latched meant no strikes | survived |  |
| 336 | 26 | other | pwm_mask's modulator input is cut while either overcurrent window trip is asserted, a cycle-by-cycle gate cut the design leaves to En. | survived |  |
| 337 | 26 | field | reg_file's register address has its two low bits swapped, as if the address were wired in the wrong order from spi_slave. | killed | 81 testbench checks |
| 338 | 26 | boundary | hiccup_timer sees the strike level saturated at 1, so the cool-down doubling stops after the first strike. | killed | 2 testbench checks |
| 339 | 26 | other | pwm_stats measures the modulator PWM only in S_SS and S_RUN, as if measurement only mattered while switching. | survived |  |
| 340 | 27 | wrong_event | fault_cause's record is also cleared when the hiccup cool-down finishes, as if the retry started a new fault episode, instead of only after the host reads 0x20 | killed | 3 testbench checks |
| 341 | 27 | reset_init | pwm_stats is cleared and held in reset throughout the S_HICCUP cool-down, as if the measurements were per-start-up | survived |  |
| 342 | 27 | missing_case | The switch-press pulse that restores the host enable only reaches reg_file while the supervisor is in S_OFF | survived |  |
| 343 | 27 | missing_case | reg_file's over-temperature status bit is gated by the gate-driver enable, as if over-temperature only matters while switching | killed | 1 testbench checks |
| 344 | 27 | missing_case | reg_file's SCR latch status bit is only reported while the supervisor is in S_RUN | killed | 2 testbench checks |
| 345 | 27 | missing_case | Supervisor ignores the CPLD's own strike latch while in soft start, so the hard-fault rule is applied in every state except S_SS. | survived |  |
| 346 | 27 | field | FCOUNT_RUN telemetry is shown only while the supervisor is in S_RUN, though the RUN window count must stay readable after the converter leaves S_RUN. | survived |  |
| 347 | 27 | boundary | The CS_n glitch filter takes one clock longer to see chip select go high (deselect) than to see it go low, unlike the SCK and MOSI filters. | survived |  |
| 348 | 27 | boundary | The CS_n glitch filter takes one clock longer to see chip select go low (select) than to see it go high, so selection is skewed against the SCK and MOSI filters. | survived |  |
| 349 | 28 | boundary | A host-written soft-start trip threshold of zero is silently raised to one at fault_arbiter | survived |  |
| 350 | 28 | boundary | A host-written MAX_ON limit of zero falls back to the 75% default ceiling at soft_start | survived |  |
| 351 | 28 | missing_case | soft_start's ramp is only run on the first start (no strikes outstanding), forgetting the retry ramps after a hiccup | killed | 31 testbench checks |
| 352 | 28 | boundary | The host-written hiccup base is capped at the 5 ms default, so it can be shortened but never lengthened | survived |  |
| 353 | 28 | boundary | The host-written strike limit is capped at the default, so it can be lowered but never raised | lint | make lint: CMPCONST |
| 354 | 28 | boundary | The host-written RUN trip threshold is capped at the default, so it can be lowered but never raised | survived |  |
| 355 | 28 | boundary | The host-written ramp step length is capped at the default, so the soft start can be sped up but never slowed | survived |  |
| 356 | 29 | reset_init | fault_arbiter is held in reset while the host CONTROL enable is clear, so its window counts and CP history restart on every host disable. | survived |  |
| 357 | 29 | other | pwm_mask only sees the modulator PWM while the host CONTROL enable is set, adding a logic shutdown on the gate PWM for a host disable. | survived |  |
| 358 | 29 | reset_init | fault_cause is held in reset while the debounced enable switch is off, as if switching the board off ended the fault episode | survived |  |
| 359 | 29 | reset_init | strike_counter is cleared by a fresh enable-switch press, as if re-pressing the switch earned a new set of strikes | survived |  |
| 360 | 29 | reset_init | reg_file is reset whenever the supervisor is in the hiccup cool-down, as if a hiccup restored the host configuration defaults | killed | 30 testbench checks |
| 361 | 29 | missing_case | fault_LED's running input also counts soft start, so the green LED is lit during the ramp as well as in S_RUN | survived |  |
| 362 | 29 | field | PREV_PERIOD telemetry is shown only while the supervisor is in S_RUN, though the measurement is meant to be readable in every state | survived |  |
| 363 | 29 | priority | fault_LED shows over-temperature only when UVLO is not also asserted, so UVLO outranks OTP on the indicators | killed | 2 testbench checks |
| 364 | 29 | reset_init | The fault-log timestamp is restarted during every hiccup cool-down, as if each hiccup began a new time base | survived |  |
| 365 | 29 | missing_case | FAULT_CAUSE is hidden from the host while the converter is in S_SS or S_RUN, as if the log only mattered after shutdown | killed | 3 testbench checks |
| 366 | 29 | priority | fault_cause records UVLO only when over-temperature is not also asserted, as if OTP outranked UVLO in the fault log | survived |  |
| 367 | 29 | priority | reg_file's live UVLO status bit is hidden while debounced over-temperature is asserted, as if OTP outranked UVLO in the status register | survived |  |
| 368 | 29 | missing_case | DUTY_COUNT telemetry is shown only while the gate driver is enabled | survived |  |
| 369 | 29 | missing_case | The switch-press pulse that restores the host enable is ignored while the SCR latch read-back is set, as if a press could not re-enable a latched board | survived |  |

Rejected by the gate in step 5 (1):

- pgood_gen takes the raw asynchronous PGOOD_comp pin instead of its synchronised copy, breaking the rule that no submodule sees a raw pin - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 13 (1):

- spi_slave takes MOSI straight from its synchroniser, bypassing the MOSI glitch filter, as if only the clock and select lines needed filtering, so data no longer has the same 8-clock delay as the filtered SCK it is sampled against - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 17 (1):

- The switch-press pulse is qualified by the host enable, as if a host veto had to outrank the physical switch, so a press is ignored exactly when the host has disabled the converter - **the same edit as pmic_top.254.AIM.176**

Rejected by the gate in step 18 (1):

- The rolling-window counts are cross-wired: FCOUNT_RUN (0x15) reports the soft-start window and FCOUNT_SS (0x16) the RUN window - **not legal code: %Error: pmic_top.sv:396:63: syntax error, unexpected '.', expecting ')'**

Rejected by the gate in step 19 (1):

- The supervisor's latch input is the SCR read-back ORed with the CPLD's own trip drive, so either source counts as 'latched' - **the lines it replaces stand in 4 places and 'line' picks none of them**

Rejected by the gate in step 20 (3):

- The 20 ms enable-switch debouncer resets to 'switch on' instead of off. - **the same edit as pmic_top.134.CST.1**
- The CS_n glitch filter resets to the selected (low) level instead of the idle-high level. - **the same edit as pmic_top.162.CST.1**
- The SCK glitch filter resets high, though Mode 0 SCK idles low. - **the same edit as pmic_top.159.CST.1**

Rejected by the gate in step 23 (2):

- placeholder - **the lines are the same before and after**
- reg_file's register address has its least significant bit forced to 0, so odd registers alias onto the even register below them - **make lint already catches it: make lint: UNUSEDSIGNAL**

Rejected by the gate in step 26 (2):

- A host-written ramp step of zero cycles is silently raised to one cycle at soft_start - **the lines it replaces stand in 2 places and 'line' picks none of them**
- The host MAX_ON limit is capped at the 75% default ceiling before soft_start, so it can be lowered but never raised - **the lines it replaces stand in 2 places and 'line' picks none of them**

Rejected by the gate in step 27 (1):

- pgood_gen's rail-in-window input is masked by the live valley-current comparator, as if an overcurrent cycle meant the rail was out of window - **the same edit as pmic_top.472.AIM.201**

Rejected by the gate in step 29 (1):

- Supervisor ignores the CPLD's own strike latch while in S_HICCUP - **the lines it replaces stand in 3 places and 'line' picks none of them**

## Every mutant

The outcome of every run the mutant was in, oldest first, as `step:outcome`.

| Mutant | The edit | Outcomes | Killed by |
|---|---|---|---|
| `pmic_top.96.AIM.11` | The PWM synchroniser gets the fault inputs' fail-safe-high reset value, as if the PWM were a fault flag | 30:survived |  |
| `pmic_top.96.AIM.154` | Master_PWM from the modulator is taken as active low (as if it were the low-side drive command), so it is inverted before its synchroniser | 30:killed | 28 testbench checks |
| `pmic_top.96.AIM.169` | Master_PWM goes through the short symmetric SPI glitch filter after its synchroniser, as if switch-node pickup on the modulator line needed the same 160 ns filter as SCK, so every block's cycle reference is delayed and short pulses are swallowed | 30:killed | 3 testbench checks |
| `pmic_top.96.ICS.1` | .async_in of u_osc_sync and u_cp_sync swapped | 30:killed | 2 testbench checks |
| `pmic_top.97.CST.1` | u_cp_sync parameter RESET_VALUE: 1'b1 -> 1'b0 | 30:survived |  |
| `pmic_top.97.ICS.1` | .async_in of u_cp_sync and u_otp_sync swapped | 30:killed | 54 testbench checks |
| `pmic_top.98.CST.1` | u_otp_sync parameter RESET_VALUE: 1'b1 -> 1'b0 | 30:survived |  |
| `pmic_top.98.ICS.1` | .async_in of u_otp_sync and u_uvlo_sync swapped | 30:killed | 9 testbench checks |
| `pmic_top.99.CST.1` | u_uvlo_sync parameter RESET_VALUE: 1'b1 -> 1'b0 | 30:survived |  |
| `pmic_top.99.ICS.1` | .async_in of u_uvlo_sync and u_latch_stat_sync swapped | 30:killed | 9 testbench checks |
| `pmic_top.100.CST.1` | u_latch_stat_sync parameter RESET_VALUE: 1'b1 -> 1'b0 | 30:survived |  |
| `pmic_top.100.ICS.1` | .async_in of u_latch_stat_sync and u_pgood_comp_sync swapped | 30:killed | 109 testbench checks |
| `pmic_top.101.ICS.1` | .async_in of u_pgood_comp_sync and u_en_from_switch_sync swapped | 30:killed | 42 testbench checks |
| `pmic_top.102.ICS.1` | .async_in of u_en_from_switch_sync and u_sck_sync swapped | 30:killed | 179 testbench checks |
| `pmic_top.113.ICS.1` | .async_in of u_sck_sync and u_cs_sync swapped | 30:killed | 30 testbench checks |
| `pmic_top.114.CST.1` | u_cs_sync parameter RESET_VALUE: 1'b1 -> 1'b0 | 30:survived |  |
| `pmic_top.114.ICS.1` | .async_in of u_cs_sync and u_mosi_sync swapped | 30:killed | 30 testbench checks |
| `pmic_top.132.AIM.255` | The enable switch debouncer asserts after 2 ms while it still releases after 20 ms. | 30:killed | 8 testbench checks |
| `pmic_top.132.AIM.76` | The enable-switch debounce time is converted with ms_to_sw_cycles instead of ms_to_clks, so the debouncer, which counts clk ticks, gets 9000 clocks (180 us) instead of 20 ms | 30:killed | 33 testbench checks |
| `pmic_top.132.CST.1` | u_en_from_switch_db parameter ASSERT_CLKS: 20 -> 19 | 30:killed | 8 testbench checks |
| `pmic_top.132.CST.2` | u_en_from_switch_db parameter ASSERT_CLKS: 20 -> 21 | 30:killed | 5 testbench checks |
| `pmic_top.133.AIM.243` | The enable switch debouncer releases after 2 ms instead of the symmetric 20 ms, while it still asserts after 20 ms. | 30:killed | 7 testbench checks |
| `pmic_top.133.AIM.9` | The enable switch debouncer gets the fault-flag asymmetric release time (assert/5, 4 ms) instead of the symmetric 20 ms | 30:killed | 7 testbench checks |
| `pmic_top.133.CST.1` | u_en_from_switch_db parameter RELEASE_CLKS: 20 -> 19 | 30:killed | 3 testbench checks |
| `pmic_top.133.CST.2` | u_en_from_switch_db parameter RELEASE_CLKS: 20 -> 21 | 30:killed | 6 testbench checks |
| `pmic_top.134.CST.1` | u_en_from_switch_db parameter RESET_VALUE: 1'b0 -> 1'b1 | 30:killed | 52 testbench checks |
| `pmic_top.136.AIM.131` | The 20 ms enable debouncer is fed the combined enable (switch AND host CONTROL enable) instead of the physical switch alone, as if 'the enable' to be debounced were the supervisor's g_en | 30:survived |  |
| `pmic_top.136.AIM.151` | The physical enable switch is treated as active low (a switch to ground with a pull-up), so its synchronised level is inverted before the 20 ms debouncer | 30:killed | 122 testbench checks |
| `pmic_top.136.ICS.1` | .flag_in of u_en_from_switch_db and u_OTP_sync_db swapped | 30:killed | 119 testbench checks |
| `pmic_top.138.AIM.149` | The over-temperature comparator is read as active low (the open-drain thermal-warning convention), so its synchronised level is inverted before debouncing | 30:killed | 111 testbench checks |
| `pmic_top.138.AIM.26` | OTP debouncer copied from the enable-switch instance above it: symmetric 20 ms qualification instead of the fault-flag default of 1 ms assert and 200 us release | 30:killed | 11 testbench checks |
| `pmic_top.138.AIM.281` | The OTP debouncer is made symmetric at 1 ms, so its release takes 1 ms instead of the fault-flag 200 us | 30:killed | 4 testbench checks |
| `pmic_top.138.AIM.75` | OTP debouncer is given the enable's fail-safe-low reset value, so over-temperature reads clear out of reset while its synchroniser resets high | 30:killed | 1 testbench checks |
| `pmic_top.138.AIM.81` | The OTP debouncer's asymmetry is reversed: 200 us to assert and 1 ms to release, the 'trip fast, clear slow' habit applied where the design wants assert to be the longer qualification | 30:killed | 12 testbench checks |
| `pmic_top.138.AIM.88` | The OTP debouncer is copied from the SPI glitch filters, so over-temperature is qualified in 8 clocks (160 ns) both ways instead of the fault-flag 1 ms assert and 200 us release | 30:killed | 5 testbench checks |
| `pmic_top.138.ICS.1` | .flag_in of u_OTP_sync_db and u_UVLO_sync_db swapped | 30:killed | 9 testbench checks |
| `pmic_top.139.AIM.10` | The UVLO debouncer is given the enable's fail-safe-low reset value instead of fault-asserted high, so it disagrees with its high-resetting synchroniser | 30:killed | 1 testbench checks |
| `pmic_top.139.AIM.119` | The UVLO debouncer is copied from the SPI glitch filters, so input undervoltage qualifies in 8 clocks (160 ns) both ways instead of the fault-flag 1 ms assert and 200 us release | 30:killed | 4 testbench checks |
| `pmic_top.139.AIM.147` | The UVLO comparator is read as an 'input good' signal (high when the input rail is above threshold), so its synchronised level is inverted before debouncing | 30:killed | 116 testbench checks |
| `pmic_top.139.AIM.195` | UVLO is only qualified while the gate driver is enabled. This borrows the 'a routine power-down asserts UVLO' rule to ignore UVLO when not switching, so the debounced UVLO the FSM sees drops in S_OFF. | 30:killed | 4 testbench checks |
| `pmic_top.139.AIM.33` | UVLO debouncer's asymmetry is reversed (fast 200 us assert, slow 1 ms release), the usual 'trip fast, clear slow' rule misapplied where the header wants assert to be the longer qualification | 30:killed | 9 testbench checks |
| `pmic_top.139.AIM.83` | The UVLO debouncer is copied from the enable-switch instance above it, so it gets the symmetric 20 ms switch qualification instead of the fault-flag default of 1 ms assert and 200 us release | 30:killed | 14 testbench checks |
| `pmic_top.139.ICS.1` | .flag_in of u_UVLO_sync_db and u_latch_stat_sync_db swapped | 30:killed | 9 testbench checks |
| `pmic_top.140.AIM.105` | The CPLD's own strike trip latch_out is ORed into the SCR read-back before debouncing, as if the read-back had to follow the CPLD's drive, so the latch read-back no longer reports only the physical SCR | 30:survived |  |
| `pmic_top.140.AIM.148` | The SCR latch read-back is taken as active low (the anode node pulled down when the SCR fires), so the synchronised read-back is inverted before debouncing | 30:killed | 120 testbench checks |
| `pmic_top.140.AIM.34` | The latch read-back debouncer is given the short symmetric SPI glitch-filter length (8 clocks) instead of the fault-flag 1 ms / 200 us qualification | 30:killed | 2 testbench checks |
| `pmic_top.140.AIM.80` | The latch read-back debouncer is given the enable's fail-safe-low reset value, so the SCR latch reads clear out of reset although its synchroniser resets high | 30:survived |  |
| `pmic_top.140.AIM.84` | The SCR latch read-back debouncer has its asymmetry reversed: it asserts after 200 us and releases after 1 ms, the 'trip fast, clear slow' habit applied where the fault flags want assert to be the longer qualification | 30:killed | 4 testbench checks |
| `pmic_top.140.AIM.87` | The SCR latch read-back debouncer is copied from the enable-switch instance, so it gets the symmetric 20 ms switch qualification instead of the fault-flag default of 1 ms assert and 200 us release | 30:killed | 8 testbench checks |
| `pmic_top.140.ICS.1` | .flag_in of u_latch_stat_sync_db and u_sck_filt swapped | 30:killed | 114 testbench checks |
| `pmic_top.159.AIM.12` | The SCK filter is instanced with the fault-flag debounce defaults instead of the short symmetric SPI_FILTER_CLKS | 30:killed | 110 testbench checks |
| `pmic_top.159.AIM.289` | The SCK glitch filter releases one clock later than it asserts, so the filtered falling SCK edge is delayed one clock relative to the rising edge and to MOSI. | 30:survived |  |
| `pmic_top.159.CST.1` | u_sck_filt parameter RESET_VALUE: 1'b0 -> 1'b1 | 30:survived |  |
| `pmic_top.160.ICS.1` | .flag_in of u_sck_filt and u_cs_filt swapped | 30:killed | 30 testbench checks |
| `pmic_top.162.AIM.238` | The CS_n glitch filter is given half the SPI filter length, as if chip select only had to beat the first SCK edge, against the header's rule that all three SPI filters carry identical parameters | 30:survived |  |
| `pmic_top.162.AIM.347` | The CS_n glitch filter takes one clock longer to see chip select go high (deselect) than to see it go low, unlike the SCK and MOSI filters. | 30:survived |  |
| `pmic_top.162.AIM.348` | The CS_n glitch filter takes one clock longer to see chip select go low (select) than to see it go high, so selection is skewed against the SCK and MOSI filters. | 30:survived |  |
| `pmic_top.162.AIM.69` | The CS_n glitch filter is instanced with the fault-flag debounce defaults (1 ms high, 200 us low) instead of the short symmetric SPI_FILTER_CLKS | 30:killed | 112 testbench checks |
| `pmic_top.162.CST.1` | u_cs_filt parameter RESET_VALUE: 1'b1 -> 1'b0 | 30:survived |  |
| `pmic_top.163.ICS.1` | .flag_in of u_cs_filt and u_mosi_filt swapped | 30:killed | 30 testbench checks |
| `pmic_top.165.AIM.290` | The MOSI glitch filter asserts one clock later than it releases, so rising data bits are delayed one clock more than falling ones relative to the filtered SCK. | 30:survived |  |
| `pmic_top.165.AIM.82` | The MOSI glitch filter is instanced with the fault-flag debounce times (1 ms high, 200 us low) instead of the short symmetric SPI_FILTER_CLKS, so it no longer matches the SCK filter | 30:killed | 110 testbench checks |
| `pmic_top.165.CST.1` | u_mosi_filt parameter RESET_VALUE: 1'b0 -> 1'b1 | 30:survived |  |
| `pmic_top.227.EDG.1` | posedge clk -> negedge clk | 30:survived |  |
| `pmic_top.234.CSK.1` | if (!rst_n) -> if (1'b0): never taken | 30:survived |  |
| `pmic_top.234.CSK.2` | if (!rst_n) -> if (1'b1): always taken | 30:killed | 6 testbench checks |
| `pmic_top.234.SIB.1` | rst_n -> CS_n | 30:killed | 3 testbench checks |
| `pmic_top.234.UOD.1` | drop the '!' before rst_n | 30:killed | 6 testbench checks |
| `pmic_top.236.CST.1` | 0 -> 1 | 30:survived |  |
| `pmic_top.236.SDL.1` | delete 'en_from_switch_sync_db_d <= 0;' | 30:survived |  |
| `pmic_top.242.AIM.28` | The switch-press edge detector's delayed copy is taken from the undebounced synchronised switch instead of the debounced one it is compared with | 30:survived |  |
| `pmic_top.242.AIM.304` | The switch-press edge detector's delayed copy only updates while the host CONTROL enable is set, so it goes stale while the host has disabled the converter | 30:survived |  |
| `pmic_top.242.SDL.1` | delete 'en_from_switch_sync_db_d <= en_from_switch_sync_db;' | 30:killed | 6 testbench checks |
| `pmic_top.242.STK.1` | en_from_switch_sync_db_d stuck at all-zeros (was 'en_from_switch_sync_db') | 30:killed | 6 testbench checks |
| `pmic_top.242.STK.2` | en_from_switch_sync_db_d stuck at all-ones (was 'en_from_switch_sync_db') | 30:survived |  |
| `pmic_top.242.VNG.1` | en_from_switch_sync_db_d inverted (was 'en_from_switch_sync_db') | 30:killed | 6 testbench checks |
| `pmic_top.248.AIM.161` | The switch-press pulse en_switch_rise is registered, so it reaches reg_file one clock after the debounced switch rises instead of on the same clock | 30:survived |  |
| `pmic_top.254.AIM.15` | Switch-press edge detector compares the delayed debounced copy with the synchronised but undebounced switch | 30:survived |  |
| `pmic_top.254.AIM.176` | The switch-press pulse is taken as a rise of the combined enable (switch AND host CONTROL enable), so it is masked exactly when the host has disabled the converter, which is the one case the press is there to override | 30:survived |  |
| `pmic_top.254.AIM.187` | The switch-press pulse is suppressed while the host enable is still set, as if it were only needed to lift a veto already in place. reg_file's rule that the physical switch wins a same-clock collision with a host disable is lost. | 30:survived |  |
| `pmic_top.254.AIM.4` | The switch edge detector fires on the falling edge of the debounced switch (release) instead of the rising edge (press) | 30:survived |  |
| `pmic_top.254.AIM.42` | The switch-press detector fires on any change of the debounced switch (press and release) instead of on the press only | 30:survived |  |
| `pmic_top.254.CTD.1` | drop the term '~en_from_switch_sync_db_d' | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.254.CTD.2` | drop the term 'en_from_switch_sync_db' | 30:survived |  |
| `pmic_top.254.CTN.1` | negate the term 'en_from_switch_sync_db' | 30:survived |  |
| `pmic_top.254.DLY.1` | en_from_switch_sync_db_d -> en_from_switch_sync_db | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.254.DLY.2` | en_from_switch_sync_db -> en_from_switch_sync_db_d | 30:survived |  |
| `pmic_top.254.LCR.1` | & -> \| | 30:killed | 6 testbench checks |
| `pmic_top.254.SDL.1` | delete 'en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_' | 30:lint | make lint: UNDRIVEN, UNUSEDSIGNAL |
| `pmic_top.254.STK.1` | en_switch_rise stuck at all-zeros (was '~en_from_switch_sync_db_d & en_from_swit') | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.254.STK.2` | en_switch_rise stuck at all-ones (was '~en_from_switch_sync_db_d & en_from_swit') | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.254.UOD.1` | drop the '~' before en_from_switch_sync_db_d | 30:killed | 6 testbench checks |
| `pmic_top.254.VNG.1` | en_switch_rise inverted (was '~en_from_switch_sync_db_d & en_from_swit') | 30:killed | 6 testbench checks |
| `pmic_top.263.AIM.223` | soft_start's SS_done handshake is registered once more at the top level before the supervisor, so the end of the ramp is acted on one clock late | 30:survived |  |
| `pmic_top.263.AIM.224` | fault_arbiter's RUN window trip is retimed through a flop before the supervisor to break the counter-compare path, so the S_RUN to S_HICCUP exit lands one clock after the trip | 30:survived |  |
| `pmic_top.264.AIM.178` | The supervisor holds in S_SS after the ramp is done until the live valley-current comparator is clear, treating 'do not hand over to RUN in overcurrent' as a condition of the ramp handshake | 30:survived |  |
| `pmic_top.264.AIM.71` | Supervisor leaves soft start only when the ramp is done and the output comparator also reports the rail in window, as if 'soft start finished' meant 'output is up' | 30:killed | 1 testbench checks |
| `pmic_top.264.ICS.1` | u_supervisor: .SS_done and .en_SW swapped | 30:killed | 121 testbench checks |
| `pmic_top.266.AIM.14` | Supervisor's enable input takes the switch-press edge pulse en_switch_rise instead of the debounced switch level | 30:killed | 117 testbench checks |
| `pmic_top.266.AIM.157` | The supervisor's switch enable is ANDed with the raw synchronised switch, following a 'switch-off must act at once' idea, so only the press is debounced and a release or bounce takes effect immediately | 30:killed | 7 testbench checks |
| `pmic_top.266.AIM.316` | The physical enable switch being turned off is ignored during the hiccup cool-down | 30:killed | 2 testbench checks |
| `pmic_top.266.AIM.322` | The physical enable switch being turned off is ignored while the supervisor is in S_RUN | 30:killed | 3 testbench checks |
| `pmic_top.266.AIM.330` | The physical enable switch being turned off is ignored during soft start and honoured in the other states | 30:killed | 2 testbench checks |
| `pmic_top.266.AIM.57` | Supervisor's enable input takes the synchronised but undebounced switch, bypassing the 20 ms symmetric switch debouncer | 30:killed | 33 testbench checks |
| `pmic_top.266.ICS.1` | u_supervisor: .en_SW and .spi_enable swapped | 30:survived |  |
| `pmic_top.267.AIM.182` | The supervisor's host enable is ORed with the switch-press pulse at the top level, so a fresh press overrides a host disable on the press clock itself. reg_file already restores spi_enable on the next clock, so the override lands a clock early. | 30:survived |  |
| `pmic_top.267.AIM.300` | The host CONTROL disable is ignored while the supervisor is in S_RUN and only honoured in the other states, as if a running converter should not be stopped by the host. | 30:killed | 3 testbench checks |
| `pmic_top.267.AIM.313` | Host CONTROL disable is ignored while the supervisor is in soft start and honoured in other states | 30:killed | 1 testbench checks |
| `pmic_top.267.AIM.323` | A host CONTROL disable is ignored while the supervisor is in the S_HICCUP cool-down | 30:killed | 1 testbench checks |
| `pmic_top.267.AIM.329` | The host CONTROL disable is ignored while the supervisor is in S_OFF, so it no longer blocks start-up | 30:killed | 2 testbench checks |
| `pmic_top.267.ICS.1` | u_supervisor: .spi_enable and .latch_state swapped | 30:killed | 121 testbench checks |
| `pmic_top.268.AIM.1` | Supervisor's latch read-back is wired to the CPLD's own trip drive latch_out instead of the debounced SCR read-back latch_stat_sync_db | 30:killed | 3 testbench checks |
| `pmic_top.268.AIM.276` | Supervisor ignores the SCR latch read-back while in S_SS, as if the start-up inrush could not be a latched state | 30:killed | 1 testbench checks |
| `pmic_top.268.AIM.295` | Supervisor ignores the SCR latch read-back while in S_OFF, so a latched SCR no longer blocks the start-up check | 30:killed | 1 testbench checks |
| `pmic_top.268.AIM.296` | Supervisor ignores the SCR latch read-back while in S_RUN, so an external latch (OVP) does not move the FSM out of S_RUN | 30:killed | 2 testbench checks |
| `pmic_top.268.AIM.311` | Supervisor ignores the SCR latch read-back while in S_HICCUP, as if the cool-down already holds everything off | 30:killed | nothing named in the log |
| `pmic_top.268.AIM.59` | Supervisor's SCR latch read-back takes the synchronised but undebounced latch_stat, unlike the debounced copy the header routes to it | 30:killed | 5 testbench checks |
| `pmic_top.268.ICS.1` | u_supervisor: .latch_state and .OTP swapped | 30:killed | nothing named in the log |
| `pmic_top.269.AIM.167` | The supervisor's over-temperature input ORs the undebounced synchronised OTP flag with the debounced one ('trip at once, debounce only the release'), so the 1 ms assert qualification no longer applies to the FSM | 30:killed | 6 testbench checks |
| `pmic_top.269.AIM.2` | Supervisor's OTP input takes the synchronised but undebounced OTP flag, bypassing input_debounce | 30:killed | 10 testbench checks |
| `pmic_top.269.AIM.229` | The supervisor ignores over-temperature during S_HICCUP, on the idea that the cool-down already holds the gate off and the retry will catch it | 30:killed | 1 testbench checks |
| `pmic_top.269.AIM.242` | The supervisor ignores over-temperature while in S_RUN and acts on it only in the other states | 30:killed | 4 testbench checks |
| `pmic_top.269.AIM.244` | The supervisor ignores debounced over-temperature while in S_SS, so the rule is applied in every state except soft start. | 30:killed | 1 testbench checks |
| `pmic_top.269.AIM.252` | The supervisor ignores debounced over-temperature while in S_OFF, so the start-up check against OTP is lost. | 30:killed | 2 testbench checks |
| `pmic_top.269.AIM.305` | Over-temperature is masked at the supervisor whenever debounced UVLO is also asserted, as if UVLO outranked OTP | 30:survived |  |
| `pmic_top.269.ICS.1` | u_supervisor: .OTP and .window_trip_SS swapped | 30:killed | 18 testbench checks |
| `pmic_top.270.AIM.145` | Supervisor's soft-start overcurrent exit takes the live synchronised CP comparator instead of fault_arbiter's soft-start window trip, so the higher soft-start tolerance trip_ss is never applied | 30:killed | 1 testbench checks |
| `pmic_top.270.AIM.222` | A completed ramp outranks a soft-start overcurrent trip: window_trip_SS is masked by SS_done at the supervisor, so a same-clock trip hands over to S_RUN instead of hiccuping | 30:survived |  |
| `pmic_top.270.AIM.312` | Soft-start overcurrent trip is honoured only on the first start (no strikes outstanding), forgetting retry ramps after a hiccup | 30:survived |  |
| `pmic_top.270.AIM.46` | Supervisor's soft-start overcurrent input is wired to the RUN window trip, so the S_SS -> S_HICCUP exit is driven by a trip that fault_arbiter only raises in S_RUN | 30:killed | 1 testbench checks |
| `pmic_top.270.ICS.1` | u_supervisor: .window_trip_SS and .window_trip swapped | 30:killed | 37 testbench checks |
| `pmic_top.271.AIM.144` | Supervisor's S_RUN overcurrent exit takes the live synchronised CP comparator instead of fault_arbiter's RUN window trip, so the rolling-window duration filter is bypassed for the FSM | 30:killed | 9 testbench checks |
| `pmic_top.271.AIM.251` | The supervisor acts on the RUN overcurrent window trip only while PGOOD is qualified. | 30:killed | 21 testbench checks |
| `pmic_top.271.AIM.331` | The RUN overcurrent window trip is honoured only when no strikes are outstanding, forgetting retries after a hiccup | 30:killed | 8 testbench checks |
| `pmic_top.271.AIM.70` | Supervisor's S_RUN overcurrent exit is wired to the soft-start window trip window_trip_SS, so a RUN window trip never sends the FSM from S_RUN to S_HICCUP | 30:killed | 33 testbench checks |
| `pmic_top.271.ICS.1` | u_supervisor: .window_trip and .latch_assert swapped | 30:killed | 25 testbench checks |
| `pmic_top.272.AIM.30` | Supervisor's latch_assert input is wired to the debounced SCR read-back instead of strike_counter's own trip latch_out, so the CPLD's strike latch is no longer a hard fault to the FSM | 30:killed | nothing named in the log |
| `pmic_top.272.AIM.345` | Supervisor ignores the CPLD's own strike latch while in soft start, so the hard-fault rule is applied in every state except S_SS. | 30:survived |  |
| `pmic_top.272.ICS.1` | u_supervisor: .latch_assert and .UVLO swapped | 30:killed | nothing named in the log |
| `pmic_top.273.AIM.219` | The supervisor ignores input undervoltage during soft start, as if input-rail sag from the start-up inrush were expected and had to be blanked | 30:killed | nothing named in the log |
| `pmic_top.273.AIM.241` | The supervisor ignores input undervoltage while in S_RUN, on the idea that a running converter rides through input sag | 30:killed | 6 testbench checks |
| `pmic_top.273.AIM.245` | The supervisor ignores debounced UVLO during the S_HICCUP cool-down, as if the gate were already off and UVLO did not matter there. | 30:killed | 2 testbench checks |
| `pmic_top.273.AIM.253` | The supervisor ignores debounced UVLO while in S_OFF, so an undervoltaged input no longer blocks start-up. | 30:killed | 1 testbench checks |
| `pmic_top.273.AIM.58` | Supervisor's UVLO input takes the synchronised but undebounced UVLO flag, so input-rail sags shorter than the 1 ms assert qualification shut the converter down | 30:killed | 7 testbench checks |
| `pmic_top.273.ICS.1` | u_supervisor: .UVLO and .hiccup_done swapped | 30:killed | 10 testbench checks |
| `pmic_top.274.AIM.163` | The supervisor's hiccup exit also waits for the synchronised valley-current comparator to clear, 'do not retry into a live overcurrent', although the header says a retry always follows hiccup_done | 30:killed | 8 testbench checks |
| `pmic_top.274.AIM.315` | The hiccup exit waits for debounced over-temperature to clear as well as the cool-down timer | 30:survived |  |
| `pmic_top.274.AIM.324` | The hiccup exit also waits for debounced UVLO to clear as well as the cool-down timer | 30:survived |  |
| `pmic_top.275.ICS.1` | u_supervisor: .en and .ss_active swapped | 30:killed | 58 testbench checks |
| `pmic_top.276.ICS.1` | u_supervisor: .ss_active and .run_active swapped | 30:killed | 72 testbench checks |
| `pmic_top.277.ICS.1` | u_supervisor: .run_active and .hiccup_active swapped | 30:killed | 77 testbench checks |
| `pmic_top.287.AIM.16` | CP_trig goes through the fault-flag input_debounce like OTP and UVLO, though the header says fault_arbiter's rolling window is its only filter | 30:killed | 32 testbench checks |
| `pmic_top.287.AIM.170` | fault_arbiter's valley-sample lookback BLANK_CLKS is sized from the LM5106 turn-on shrinkage (7 clocks, 140 ns), as if the blanking had to cover the gate driver's delay, instead of the module's 5-clock (100 ns) default | 30:survived |  |
| `pmic_top.288.AIM.269` | fault_arbiter is held in reset while the CPLD's strike latch is set | 30:survived |  |
| `pmic_top.288.AIM.356` | fault_arbiter is held in reset while the host CONTROL enable is clear, so its window counts and CP history restart on every host disable. | 30:survived |  |
| `pmic_top.289.AIM.152` | fault_arbiter is handed the RUN trip threshold minus one, as if it tripped on count > trip_run, though it already compares with >= | 30:killed | 4 testbench checks |
| `pmic_top.289.AIM.264` | fault_arbiter is handed the RUN trip threshold plus one, so the RUN window needs one more overcurrent cycle than the host configured | 30:killed | 2 testbench checks |
| `pmic_top.289.AIM.333` | A host-written RUN trip threshold of zero is raised to one at fault_arbiter | 30:survived |  |
| `pmic_top.289.AIM.354` | The host-written RUN trip threshold is capped at the default, so it can be lowered but never raised | 30:survived |  |
| `pmic_top.289.ICS.1` | u_fault_arbiter: .trip_run and .trip_ss swapped | 30:killed | 38 testbench checks |
| `pmic_top.290.AIM.173` | fault_arbiter is handed the soft-start trip threshold minus one, as if it tripped on count > trip_ss, though it already compares with >= | 30:killed | 1 testbench checks |
| `pmic_top.290.AIM.181` | fault_arbiter's soft-start trip threshold is floored at the RUN threshold, enforcing the package note that S_SS is 'more tolerant', so a legal host write of trip_ss below trip_run is overridden | 30:survived |  |
| `pmic_top.290.AIM.265` | fault_arbiter is handed the soft-start trip threshold plus one, so soft start tolerates one more overcurrent cycle than configured | 30:killed | 1 testbench checks |
| `pmic_top.290.AIM.349` | A host-written soft-start trip threshold of zero is silently raised to one at fault_arbiter | 30:survived |  |
| `pmic_top.293.AIM.89` | fault_arbiter's valley-sample cycle boundary is taken from the masked, registered gate PWM_out instead of the synchronised modulator PWM, so each per-cycle CP sample lands one clock after the modulator's turn-on edge | 30:survived |  |
| `pmic_top.293.AIM.94` | fault_arbiter's per-cycle CP sample is taken at high-side turn-off (the falling PWM edge, near peak current) instead of at turn-on (the valley), mixing up which edge ends low-side conduction | 30:survived |  |
| `pmic_top.293.ICS.1` | u_fault_arbiter: .pwm_sync and .cp_sync swapped | 30:killed | 42 testbench checks |
| `pmic_top.294.AIM.110` | fault_arbiter's current flag is qualified by the modulator PWM, as if the current comparator were only valid during high-side on-time, though it is a valley comparator sampled in low-side conduction | 30:killed | 42 testbench checks |
| `pmic_top.294.AIM.146` | The valley-current comparator is taken as active low (open-drain fault convention) at fault_arbiter, so a low CP_trig counts as an overcurrent cycle | 30:killed | 38 testbench checks |
| `pmic_top.294.AIM.285` | fault_arbiter only sees the valley-current comparator while PGOOD is qualified, as if overcurrent only mattered with the rail in regulation | 30:killed | 38 testbench checks |
| `pmic_top.294.AIM.60` | fault_arbiter's current flag is wired to the raw CP_trig pin instead of its synchronised copy, while its cycle boundary still comes from the synchronised PWM | 30:survived |  |
| `pmic_top.294.ICS.1` | u_fault_arbiter: .cp_sync and .ss_active swapped | 30:killed | 38 testbench checks |
| `pmic_top.295.AIM.156` | fault_arbiter's soft-start scope also covers S_HICCUP, as if the cool-down and its soft-start retry were one episode, so the overcurrent windows and the CP history are not cleared during the hiccup | 30:killed | 12 testbench checks |
| `pmic_top.295.AIM.177` | fault_arbiter's soft-start scope is limited to the unfinished ramp (S_SS and not SS_done), so on the last S_SS clock it sees neither state active and clears both windows and the CP history | 30:survived |  |
| `pmic_top.295.AIM.297` | fault_arbiter's soft-start window is only armed on the first start (no strikes outstanding), forgetting the retry ramps after a hiccup | 30:survived |  |
| `pmic_top.295.AIM.45` | fault_arbiter's soft-start gate is wired to the gate-driver enable En, so window_trip_SS is not limited to S_SS and can assert in S_RUN from the frozen soft-start count | 30:survived |  |
| `pmic_top.295.ICS.1` | u_fault_arbiter: .ss_active and .run_active swapped | 30:killed | 38 testbench checks |
| `pmic_top.296.AIM.25` | fault_arbiter's run window is qualified on the gate-driver enable En instead of run_active, so soft-start samples go into the RUN window | 30:killed | 1 testbench checks |
| `pmic_top.296.AIM.254` | fault_arbiter's RUN window also samples during S_SS, so soft-start valley overcurrent cycles also go into the RUN window. | 30:killed | 1 testbench checks |
| `pmic_top.296.AIM.35` | fault_arbiter's RUN window is enabled by the qualified PGOOD instead of run_active, so overcurrent in S_RUN is only counted while the rail is in regulation | 30:killed | 25 testbench checks |
| `pmic_top.297.ICS.1` | u_fault_arbiter: .window_trip and .window_trip_SS swapped | 30:killed | 37 testbench checks |
| `pmic_top.300.AIM.190` | hiccup_timer's cool-down counter is sized from the default 5 ms base instead of the largest legal host-written base (HICCUP_BASE_MAX_CLKS), which is the sizing mistake the package warns against | 30:survived |  |
| `pmic_top.300.AIM.221` | The hiccup_done handshake from hiccup_timer is registered once more at the top level before the supervisor, so the cool-down end is acted on one clock late | 30:survived |  |
| `pmic_top.301.AIM.288` | hiccup_timer is held in reset whenever the gate driver is disabled, forgetting that En is low throughout the hiccup cool-down it times | 30:killed | 53 testbench checks |
| `pmic_top.302.AIM.136` | The per-strike doubling of the hiccup cool-down is also applied at the call site, so hiccup_timer gets a base already shifted by strike_level and shifts it again: each strike quadruples the interval instead of doubling it. | 30:killed | 6 testbench checks |
| `pmic_top.302.AIM.155` | hiccup_timer is handed hiccup_base minus one, an off-by-one 'fix' for its counter matching at the target, which shortens every cool-down by 2**strike_level clocks | 30:survived |  |
| `pmic_top.302.AIM.267` | hiccup_timer is handed the host cool-down base plus one clock | 30:survived |  |
| `pmic_top.302.AIM.332` | A host-written hiccup base of zero falls back to the 5 ms default at hiccup_timer | 30:survived |  |
| `pmic_top.302.AIM.352` | The host-written hiccup base is capped at the 5 ms default, so it can be shortened but never lengthened | 30:survived |  |
| `pmic_top.303.AIM.132` | hiccup_timer is kept armed through the soft-start retry as well as S_HICCUP, as if cool-down plus re-ramp were one episode, so hiccup_done is not cleared on leaving S_HICCUP for S_SS | 30:survived |  |
| `pmic_top.303.AIM.314` | hiccup_timer is armed by the soft-start state instead of the hiccup state | 30:killed | 53 testbench checks |
| `pmic_top.304.AIM.101` | hiccup_timer is given strike_level minus one, as if the strike count had not already been incremented on entry to S_HICCUP, so each cool-down is half its intended length | 30:killed | 7 testbench checks |
| `pmic_top.304.AIM.106` | hiccup_timer is handed strike_level plus one, as if it had to anticipate strike_counter's increment on entry to S_HICCUP, so every cool-down is one doubling longer than the strike count calls for | 30:killed | 6 testbench checks |
| `pmic_top.304.AIM.20` | Hiccup back-off is scaled by the configured strike limit max_strikes instead of the current strike_level | 30:killed | 7 testbench checks |
| `pmic_top.304.AIM.335` | hiccup_timer sees a zero strike level once the CPLD strike latch is set, as if latched meant no strikes | 30:survived |  |
| `pmic_top.304.AIM.338` | hiccup_timer sees the strike level saturated at 1, so the cool-down doubling stops after the first strike. | 30:killed | 2 testbench checks |
| `pmic_top.307.AIM.211` | latch_out is retimed through an extra output flop 'because it drives the SCR gate', though the header says it is driven straight from strike_counter's latch_assert | 30:survived |  |
| `pmic_top.308.AIM.114` | The CPLD's trip drive latch_out is released once the debounced SCR read-back shows the latch set, as if the self-holding SCR needed the drive only until it fired, instead of following strike_counter's set-only latch_assert | 30:killed | 2 testbench checks |
| `pmic_top.308.AIM.203` | The debounced over-temperature flag is added as a second CPLD trip source into the shared SCR latch, as if OTP were a hard fault to latch, instead of latch_out following strike_counter's latch_assert alone | 30:killed | 30 testbench checks |
| `pmic_top.308.AIM.218` | The CPLD's trip drive latch_out is held on while the debounced SCR read-back is set, as if the gate drive had to sustain the SCR, instead of following strike_counter's latch_assert alone | 30:killed | 7 testbench checks |
| `pmic_top.309.AIM.159` | strike_counter is reset whenever the debounced enable switch is off, as if cycling the switch earned a fresh set of strikes, though latch_assert must be cleared only by rst_n together with the physical SCR | 30:survived |  |
| `pmic_top.309.AIM.246` | strike_counter is also reset while the host CONTROL enable is clear, as if a host disable earned a fresh set of strikes. | 30:survived |  |
| `pmic_top.309.AIM.283` | strike_counter is cleared whenever debounced over-temperature is asserted, as if an OTP shutdown earned a fresh set of strikes | 30:killed | 1 testbench checks |
| `pmic_top.309.AIM.291` | strike_counter is cleared whenever debounced input UVLO is asserted, as if an input collapse earned a fresh set of strikes. | 30:killed | 1 testbench checks |
| `pmic_top.309.AIM.359` | strike_counter is cleared by a fresh enable-switch press, as if re-pressing the switch earned a new set of strikes | 30:survived |  |
| `pmic_top.310.AIM.118` | strike_counter is handed the strike limit minus one, a second off-by-one fix on top of the one strike_counter already makes by comparing with max_strikes-1 | 30:killed | 13 testbench checks |
| `pmic_top.310.AIM.236` | strike_counter is given the strike limit plus one, as if MAX_STRIKES counted the hiccups allowed before the latching strike rather than the latching strike itself | 30:killed | 5 testbench checks |
| `pmic_top.310.AIM.317` | A host-written strike limit of zero is silently raised to one at the strike_counter | 30:survived |  |
| `pmic_top.310.AIM.353` | The host-written strike limit is capped at the default, so it can be lowered but never raised | 30:lint | make lint: CMPCONST |
| `pmic_top.311.AIM.142` | strike_counter is handed the clean-run target minus one, taking the counter to count from zero to target-1, although it clears strikes when clean_counter equals the target itself | 30:survived |  |
| `pmic_top.311.AIM.263` | strike_counter is handed the clean-run target plus one, so the clean-run streak needs one more cycle than the host configured | 30:survived |  |
| `pmic_top.311.AIM.334` | A host-written clean-run target of zero falls back to the default CLEAN_RUN_CYCLES at strike_counter | 30:survived |  |
| `pmic_top.312.AIM.250` | strike_counter is given the inverted modulator PWM, so its clean-run cycles are counted at the high-side turn-on edge instead of at the end of each pulse. | 30:survived |  |
| `pmic_top.312.AIM.258` | strike_counter's clean-run cycle counter is fed the raw asynchronous Osc_in pin instead of the synchronised modulator PWM. | 30:survived |  |
| `pmic_top.312.AIM.96` | strike_counter takes its clean-run cycle boundary from the masked, registered gate PWM_out instead of the synchronised modulator PWM | 30:survived |  |
| `pmic_top.312.ICS.1` | u_strike_counter: .pwm_sync and .hiccup_active swapped | 30:killed | 41 testbench checks |
| `pmic_top.313.AIM.206` | strike_counter counts a strike on the overcurrent window trip itself instead of on entry into S_HICCUP, as if 'a strike' were the trip rather than the hiccup it causes | 30:survived |  |
| `pmic_top.313.AIM.277` | strike_counter does not count a strike on a hiccup entry while the SCR already reads latched | 30:survived |  |
| `pmic_top.313.AIM.278` | strike_counter takes its strike event from entry into S_RUN (run_active) instead of entry into S_HICCUP | 30:killed | 26 testbench checks |
| `pmic_top.313.AIM.328` | strike_counter's hiccup event also includes the hiccup_done pulse from the timer, so a strike is taken on entering the cool-down and again when it finishes | 30:survived |  |
| `pmic_top.313.AIM.39` | strike_counter counts a strike on every entry into soft start (each retry, and the first power-up) instead of on each entry into S_HICCUP | 30:killed | 25 testbench checks |
| `pmic_top.313.AIM.50` | strike_counter counts a strike on every gate-driver shutdown (En falling, or low at reset) instead of on each entry into S_HICCUP | 30:killed | 33 testbench checks |
| `pmic_top.313.AIM.86` | strike_counter counts a strike when the hiccup cool-down finishes (hiccup_done) instead of when S_HICCUP is entered | 30:killed | 10 testbench checks |
| `pmic_top.313.ICS.1` | u_strike_counter: .hiccup_active and .run_active swapped | 30:killed | 40 testbench checks |
| `pmic_top.314.AIM.19` | strike_counter's clean-run streak is gated on En instead of run_active, so it is not broken by soft-start time | 30:killed | 2 testbench checks |
| `pmic_top.314.AIM.29` | strike_counter's clean-run streak is gated on the qualified PGOOD instead of run_active, so 'clean running' is taken to mean 'rail in regulation' | 30:killed | 7 testbench checks |
| `pmic_top.314.ICS.1` | u_strike_counter: .run_active and .window_trip swapped | 30:killed | 6 testbench checks |
| `pmic_top.315.AIM.200` | strike_counter's clean-run streak is also broken whenever the output comparator reports the rail out of window, so 'fault-free running' is taken to need the rail in regulation as well as no overcurrent window trip. | 30:survived |  |
| `pmic_top.315.AIM.268` | strike_counter's clean-run streak is broken by the soft-start window trip instead of the RUN window trip | 30:survived |  |
| `pmic_top.315.AIM.325` | strike_counter's clean-run streak is broken by either overcurrent window trip, not only the RUN window trip | 30:survived |  |
| `pmic_top.315.AIM.52` | strike_counter breaks its clean-run streak on any CP comparator assertion instead of on the window trip, so 'fault-free' is taken to mean no overcurrent cycle at all | 30:survived |  |
| `pmic_top.319.AIM.126` | soft_start's ramp floor is set from the wanted gate on-time MIN_GATE_ON_NS alone, without the LM5106 turn-on shrinkage, so the floor is 6 clocks instead of 12 | 30:killed | 8 testbench checks |
| `pmic_top.319.AIM.231` | soft_start's ramp floor is given the summed floor in nanoseconds (240) without ns_to_clks, so a value in ns is used as a clk count | 30:killed | 17 testbench checks |
| `pmic_top.321.AIM.260` | soft_start counts its ramp cycles on the raw asynchronous Osc_in pin instead of the synchronised modulator PWM | 30:survived |  |
| `pmic_top.321.AIM.37` | soft_start counts its ramp steps on falling edges of the masked PWM_out instead of the synchronised modulator PWM, so each step lands when pwm_mask truncates the pulse rather than after the pulse ends | 30:killed | 6 testbench checks |
| `pmic_top.321.AIM.95` | soft_start counts ramp cycles and widens the ceiling at the PWM turn-on edge instead of after each pulse has ended, so each step lands as a pulse starts | 30:survived |  |
| `pmic_top.321.ICS.1` | u_soft_start: .pwm_sync and .ss_active swapped | 30:killed | 24 testbench checks |
| `pmic_top.322.AIM.168` | soft_start's ramp runs through the hiccup cool-down as well as S_SS, as if cool-down plus retry were one ramp period, so the ceiling keeps widening while the gate driver is off | 30:killed | 4 testbench checks |
| `pmic_top.322.AIM.172` | soft_start's ramp branch is enabled only while the ramp is unfinished (ss_active and not SS_done), as if a finished ramp no longer needed the S_SS branch, so on the last S_SS clock it falls into the reset-to-floor branch | 30:killed | 19 testbench checks |
| `pmic_top.322.AIM.351` | soft_start's ramp is only run on the first start (no strikes outstanding), forgetting the retry ramps after a hiccup | 30:killed | 31 testbench checks |
| `pmic_top.322.AIM.44` | soft_start's ramp branch is enabled by the gate-driver enable En instead of ss_active, so the ramp and clamp logic also runs through S_RUN | 30:survived |  |
| `pmic_top.322.ICS.1` | u_soft_start: .ss_active and .run_active swapped | 30:killed | 24 testbench checks |
| `pmic_top.323.AIM.257` | soft_start's 'running' hold input is fed ss_active instead of run_active, so the ramped ceiling is not held in S_RUN. | 30:killed | 19 testbench checks |
| `pmic_top.323.AIM.48` | soft_start holds its ramped ceiling while PGOOD is asserted instead of while the supervisor is in S_RUN, so 'running' is taken to mean 'rail qualified good' | 30:killed | 19 testbench checks |
| `pmic_top.323.AIM.56` | soft_start's hold branch is keyed on its own SS_done ('ramp finished') instead of S_RUN, so once a ramp completes it is never reset to the floor | 30:killed | 7 testbench checks |
| `pmic_top.323.AIM.97` | soft_start's hold branch covers S_HICCUP as well as S_RUN, so a hiccup does not reset the ramped ceiling and SS_done to the floor; only S_OFF does | 30:killed | 4 testbench checks |
| `pmic_top.325.AIM.180` | soft_start's ramp target is floored at the 75% default ceiling, from the package rule that the digital mask must stay above the analog clamp and never be the primary limiter, so a host-lowered MAX_ON limit is overridden | 30:killed | 2 testbench checks |
| `pmic_top.325.AIM.185` | soft_start is handed the host on-time limit minus the ramp floor, as if MAX_ON were the span the ramp climbs above MIN_ON_COUNTS rather than the final ceiling itself | 30:killed | 16 testbench checks |
| `pmic_top.325.AIM.319` | soft_start is given the host MAX_ON limit minus one, so the final ramp ceiling falls one clock short of the host-written limit. | 30:killed | 13 testbench checks |
| `pmic_top.325.AIM.350` | A host-written MAX_ON limit of zero falls back to the 75% default ceiling at soft_start | 30:survived |  |
| `pmic_top.326.AIM.127` | soft_start is handed cycles_per_step minus one, an off-by-one fix applied a second time on top of soft_start's own compare against cycles_per_step-1 | 30:killed | 2 testbench checks |
| `pmic_top.326.AIM.239` | The per-strike doubling meant for the hiccup cool-down is also applied to soft_start's ramp rate, so each strike doubles the switching cycles held at every ceiling step of the retry ramp | 30:killed | 2 testbench checks |
| `pmic_top.326.AIM.266` | soft_start is handed cycles_per_step plus one, so every ramp step holds one extra switching cycle | 30:killed | 2 testbench checks |
| `pmic_top.326.AIM.355` | The host-written ramp step length is capped at the default, so the soft start can be sped up but never slowed | 30:survived |  |
| `pmic_top.329.AIM.212` | The gate PWM gets a second pin register at the top level for glitch-free output, although pwm_mask's output is already a flop | 30:survived |  |
| `pmic_top.331.AIM.279` | pwm_mask is held in reset whenever the gate driver is disabled, so its state restarts at every enable | 30:killed | 2 testbench checks |
| `pmic_top.331.AIM.310` | pwm_mask is held in reset while the host CONTROL enable is clear, so its masking state restarts at each host re-enable | 30:survived |  |
| `pmic_top.332.AIM.100` | pwm_mask's PWM input is gated by the gate-driver enable En, adding the second logic shutdown path that the header explicitly rules out | 30:killed | 2 testbench checks |
| `pmic_top.332.AIM.162` | The valley-current comparator is mistaken for a peak current limit, so pwm_mask's PWM is cut on any clock where CP_trig is high, a cycle-by-cycle limit the design does not have | 30:survived |  |
| `pmic_top.332.AIM.320` | pwm_mask is handed the inverted modulator PWM, as if the gate command were active low | 30:killed | 28 testbench checks |
| `pmic_top.332.AIM.321` | pwm_mask only sees the modulator PWM in S_RUN, as if the mask were only needed once running, so soft start passes no gate pulses | 30:killed | 6 testbench checks |
| `pmic_top.332.AIM.326` | pwm_mask's modulator input is cut while the CPLD's strike latch is set, as if a latched-off board should also stop the gate PWM in logic | 30:survived |  |
| `pmic_top.332.AIM.336` | pwm_mask's modulator input is cut while either overcurrent window trip is asserted, a cycle-by-cycle gate cut the design leaves to En. | 30:survived |  |
| `pmic_top.332.AIM.357` | pwm_mask only sees the modulator PWM while the host CONTROL enable is set, adding a logic shutdown on the gate PWM for a host disable. | 30:survived |  |
| `pmic_top.332.AIM.61` | pwm_mask is fed the raw Osc_in pin instead of the synchronised PWM that every other block uses for the cycle | 30:killed | nothing named in the log |
| `pmic_top.333.AIM.103` | In S_RUN, pwm_mask takes its on-time ceiling straight from the host's max_on_limit register instead of the ceiling soft_start ramped to and now holds | 30:survived |  |
| `pmic_top.333.AIM.171` | pwm_mask's on-time ceiling has the LM5106 turn-on shrinkage added at the call site, so the gate on-time is meant to equal the ceiling, but the shrinkage is then counted twice because MIN_ON_COUNTS already includes it | 30:killed | 18 testbench checks |
| `pmic_top.333.AIM.318` | pwm_mask is handed the on-time ceiling minus one clock, an off-by-one in the ceiling that caps the gate pulse. | 30:killed | 13 testbench checks |
| `pmic_top.350.AIM.107` | MISO is tri-stated outside the read-data phase, following the usual shared-bus SPI slave habit, instead of being driven low as a plain output | 30:survived |  |
| `pmic_top.350.AIM.13` | MISO idles high outside the read-data phase (open-drain pull-up convention) instead of held low | 30:killed | 4 testbench checks |
| `pmic_top.350.AIM.138` | MISO is also cut by the unfiltered synchronised CS_n, so read data drops at once on a deselect (or a CS glitch) instead of following spi_slave's S_READ phase on the filtered chip select | 30:survived |  |
| `pmic_top.350.AIM.207` | MISO is retimed through an extra clk flop 'to deglitch it', though the header says both terms are already flops and MISO is driven straight from them | 30:killed | 2 testbench checks |
| `pmic_top.350.AIM.85` | MISO is enabled whenever the slave is selected (CS_n low), the usual 4-wire convention, instead of only during the read-data phase (S_READ) | 30:killed | 1 testbench checks |
| `pmic_top.350.CTD.1` | drop the term 'sdio_oe' | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.350.CTD.2` | drop the term 'sdio_out' | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.350.CTN.1` | negate the term 'sdio_oe' | 30:killed | 81 testbench checks |
| `pmic_top.350.CTN.2` | negate the term 'sdio_out' | 30:killed | 85 testbench checks |
| `pmic_top.350.LCR.1` | & -> \| | 30:killed | 83 testbench checks |
| `pmic_top.350.SIB.1` | sdio_oe -> sdio_out | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.350.SIB.2` | sdio_out -> PWM_out | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.350.SIB.3` | sdio_out -> latch_out | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.350.STK.1` | MISO stuck at all-zeros (was 'sdio_oe & sdio_out') | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.350.STK.2` | MISO stuck at all-ones (was 'sdio_oe & sdio_out') | 30:lint | make lint: UNUSEDSIGNAL |
| `pmic_top.350.VNG.1` | MISO inverted (was 'sdio_oe & sdio_out') | 30:killed | 89 testbench checks |
| `pmic_top.352.AIM.129` | spi_slave's 2 ms dead-master SCK idle timeout is converted with ms_to_sw_cycles instead of ms_to_clks, so the slave, which counts clk ticks, times out after 900 clocks (18 us) | 30:survived |  |
| `pmic_top.352.AIM.215` | The dead-master SCK idle timeout is given the 5 s host-silence watchdog interval (WD_TIMEOUT_MS) instead of its own 2 ms | 30:killed | 2 testbench checks |
| `pmic_top.353.AIM.158` | spi_slave is held in reset whenever the filtered chip select is high, meant to stop noise on a deselected bus from disturbing it, so a transaction's end at CS rise is erased before the slave can judge it | 30:killed | 53 testbench checks |
| `pmic_top.353.AIM.287` | spi_slave is held in reset while the CPLD's strike latch is set, as if a latched-off board needed no host link | 30:killed | 6 testbench checks |
| `pmic_top.354.AIM.128` | spi_slave's SCK rising edge is taken straight from the unfiltered synchronised SCK, so only the falling edge goes through the glitch filter, as if the filter were needed only on release | 30:killed | 1 testbench checks |
| `pmic_top.354.AIM.213` | spi_slave's SCK falling edge is taken straight from the unfiltered synchronised SCK, so only the rising (sampling) edge goes through the glitch filter, as if only the sample edge needed filtering | 30:survived |  |
| `pmic_top.354.AIM.92` | spi_slave is handed the inverted filtered SCK, as if the bus were CPOL=1 (Mode 3) instead of Mode 0, so it samples MOSI on the master's falling SCK edge and shifts MISO on the rising edge | 30:killed | 110 testbench checks |
| `pmic_top.354.ICS.1` | u_spi_slave: .sck and .cs_n swapped | 30:killed | 111 testbench checks |
| `pmic_top.355.AIM.117` | Chip-select deassert is taken straight from the unfiltered synchronised CS_n, so only selection goes through the glitch filter, as if 'deselect must be immediate' | 30:killed | 5 testbench checks |
| `pmic_top.355.AIM.137` | The slave is selected straight from the unfiltered synchronised CS_n and only the deselect goes through the glitch filter, as if 'selection must be immediate'. | 30:survived |  |
| `pmic_top.355.AIM.98` | spi_enable, the host's CONTROL run-enable for the converter, is mistaken for an SPI-interface enable and gates the slave's chip select, so a host that disables the converter is locked off the bus | 30:killed | 8 testbench checks |
| `pmic_top.355.AIM.99` | spi_slave is handed the inverted filtered chip select, as if CS were active high, so the idle bus looks selected and a real transaction looks deselected | 30:killed | 112 testbench checks |
| `pmic_top.355.ICS.1` | u_spi_slave: .cs_n and .sdio_in swapped | 30:killed | 111 testbench checks |
| `pmic_top.356.AIM.259` | spi_slave is given inverted MOSI, as if the data line were active low. | 30:killed | 111 testbench checks |
| `pmic_top.357.ICS.1` | u_spi_slave: .sdio_out and .sdio_oe swapped | 30:survived |  |
| `pmic_top.358.ICS.1` | u_spi_slave: .sdio_oe and .wr_en swapped | 30:killed | 106 testbench checks |
| `pmic_top.360.ICS.1` | u_spi_slave: .wr_en and .rd_first swapped | 30:killed | 49 testbench checks |
| `pmic_top.362.AIM.232` | Register read data is bit-reversed before spi_slave, as if the slave shifted MISO out LSB-first, though the bus is MSB-first | 30:killed | 70 testbench checks |
| `pmic_top.362.AIM.271` | Register read data reaches spi_slave with its nibbles swapped | 30:killed | 79 testbench checks |
| `pmic_top.362.AIM.298` | Register read data reaches spi_slave only while the host CONTROL enable is set, so reads return zero once the host has disabled the converter | 30:survived |  |
| `pmic_top.363.ICS.1` | u_spi_slave: .rd_first and .rd_byte_done swapped | 30:killed | 8 testbench checks |
| `pmic_top.364.ICS.1` | u_spi_slave: .rd_byte_done and .integrity_ok swapped | 30:killed | 48 testbench checks |
| `pmic_top.365.ICS.1` | u_spi_slave: .integrity_ok and .txn_abort swapped | 30:killed | 56 testbench checks |
| `pmic_top.369.AIM.209` | reg_file is instanced with its two magic key bytes swapped: DISABLE_KEY is set to the write-access value 0xA7 and WRITE_ACCESS_KEY to the disable value 0xD1 | 30:killed | 45 testbench checks |
| `pmic_top.369.AIM.225` | spi_slave's combinational rd_first is registered before reg_file as an ordinary strobe, so the read snapshot is taken one clock after the first read byte has already been loaded | 30:survived |  |
| `pmic_top.370.AIM.166` | reg_file is held in reset while the debounced enable switch is off, as if switching off were a full reset of the host configuration | 30:killed | 44 testbench checks |
| `pmic_top.370.AIM.270` | reg_file is reset whenever the CPLD's strike latch is set, as if a latch-off were a full reset | 30:killed | 2 testbench checks |
| `pmic_top.370.AIM.274` | reg_file is held in reset while debounced input UVLO is asserted, as if a brown-out wiped host configuration | 30:killed | 1 testbench checks |
| `pmic_top.370.AIM.360` | reg_file is reset whenever the supervisor is in the hiccup cool-down, as if a hiccup restored the host configuration defaults | 30:killed | 30 testbench checks |
| `pmic_top.373.AIM.337` | reg_file's register address has its two low bits swapped, as if the address were wired in the wrong order from spi_slave. | 30:killed | 81 testbench checks |
| `pmic_top.374.AIM.120` | reg_file's write strobe is qualified by spi_integrity_ok, as if only validated bytes should reach the register file, though reg_file stages every data byte and validates later at commit | 30:killed | 49 testbench checks |
| `pmic_top.374.AIM.184` | reg_file's 'change only in S_OFF' rule, meant for three threshold registers, is applied at the top level to the whole host write strobe, so no host write lands outside S_OFF | 30:killed | 9 testbench checks |
| `pmic_top.374.AIM.256` | Host register writes are only accepted while the host CONTROL enable is set, so a host that disabled the converter cannot write any register. | 30:killed | 4 testbench checks |
| `pmic_top.374.AIM.299` | Host register writes are ignored once the CPLD's strike latch has tripped, as if a latched-off board were locked against configuration | 30:survived |  |
| `pmic_top.374.ICS.1` | u_reg_file: .wr_en and .rd_first swapped | 30:killed | 49 testbench checks |
| `pmic_top.375.AIM.220` | Host write data is bit-reversed before reg_file, as if spi_slave assembled bytes LSB-first, though the bus is MSB-first | 30:killed | 45 testbench checks |
| `pmic_top.375.AIM.272` | Host write data reaches reg_file with its nibbles swapped | 30:killed | 48 testbench checks |
| `pmic_top.377.AIM.116` | reg_file's read snapshot of the timestamp is retaken after every read data byte clocked out instead of only on the first data byte of the read | 30:killed | 2 testbench checks |
| `pmic_top.377.AIM.214` | reg_file's timestamp snapshot is only taken for reads that begin inside the TIME bank (0x18-0x1A), though rd_first must freeze it at the start of any read | 30:survived |  |
| `pmic_top.377.ICS.1` | u_reg_file: .rd_first and .rd_byte_done swapped | 30:killed | 8 testbench checks |
| `pmic_top.378.AIM.125` | reg_file's 'data byte transferred' strobe also counts write data bytes, so a write that releases a byte at 0x20 counts as the host having read the fault record | 30:killed | 2 testbench checks |
| `pmic_top.378.AIM.327` | reg_file is told a read data byte has been transferred at the first-byte strobe as well as after each byte is clocked out, so the transfer is counted one byte early | 30:survived |  |
| `pmic_top.378.ICS.1` | u_reg_file: .rd_byte_done and .integrity_OK swapped | 30:killed | 47 testbench checks |
| `pmic_top.379.AIM.121` | reg_file commits staged writes at the end of any write transaction (integrity_ok or txn_abort), mixing up 'transaction ended' with 'transaction validated' | 30:killed | 4 testbench checks |
| `pmic_top.379.AIM.179` | reg_file's commit and discard strobes are qualified by chip select still asserted, though spi_slave raises both only after CS has risen at the end of the transaction | 30:killed | 51 testbench checks |
| `pmic_top.379.AIM.286` | reg_file's commit of a validated write is qualified by the host CONTROL enable, so staged writes are discarded while the host has disabled the converter | 30:killed | 4 testbench checks |
| `pmic_top.379.ICS.1` | u_reg_file: .integrity_OK and .txn_abort swapped | 30:killed | 55 testbench checks |
| `pmic_top.380.AIM.122` | reg_file's txn_abort is driven on every write-transaction end, valid or not, as if it only meant 'discard the temporaries now', so the bus-error tally also counts good transactions | 30:killed | 2 testbench checks |
| `pmic_top.380.ICS.1` | u_reg_file: .txn_abort and .pgood swapped | 30:killed | 7 testbench checks |
| `pmic_top.384.AIM.183` | reg_file is told the supervisor is in S_OFF whenever the gate driver is disabled, as if 'off' meant 'not switching', so S_HICCUP is reported and treated as S_OFF | 30:survived |  |
| `pmic_top.385.AIM.139` | reg_file's STATUS power-good bit is fed fault_LED's registered pgood_LED copy instead of PGOOD itself, so telemetry lags the changeover by a clock | 30:survived |  |
| `pmic_top.385.AIM.21` | reg_file's status PGOOD bit reports the synchronised output comparator instead of the qualified PGOOD | 30:survived |  |
| `pmic_top.385.ICS.1` | u_reg_file: .pgood and .latch_state swapped | 30:killed | 3 testbench checks |
| `pmic_top.386.AIM.113` | reg_file's SCR latch status bit shows only externally-originated latch trips, masking the read-back whenever the CPLD's own latch_out is driving, as if it were fault_cause's OVP inference | 30:killed | 1 testbench checks |
| `pmic_top.386.AIM.140` | reg_file's SCR latch status bit ORs in the CPLD's own trip drive latch_out, as if 'latch set' meant 'either source driving it', instead of reporting the debounced physical read-back alone | 30:survived |  |
| `pmic_top.386.AIM.23` | reg_file's latch status bit reports the CPLD's own trip drive latch_out instead of the SCR latch read-back | 30:killed | 1 testbench checks |
| `pmic_top.386.AIM.344` | reg_file's SCR latch status bit is only reported while the supervisor is in S_RUN | 30:killed | 2 testbench checks |
| `pmic_top.386.AIM.77` | reg_file's SCR latch status bit takes the synchronised but undebounced latch_stat instead of the debounced copy the supervisor acts on | 30:survived |  |
| `pmic_top.386.ICS.1` | u_reg_file: .latch_state and .en_switch swapped | 30:survived |  |
| `pmic_top.387.AIM.112` | reg_file's enable-switch status bit reports the combined enable (switch AND host CONTROL enable) instead of the physical switch alone | 30:survived |  |
| `pmic_top.387.AIM.36` | reg_file's enable-switch status bit is fed from the gate-driver enable En instead of the debounced switch level | 30:survived |  |
| `pmic_top.387.AIM.64` | reg_file's enable-switch status bit is fed the undebounced synchronised switch instead of the debounced level that gates the supervisor | 30:survived |  |
| `pmic_top.387.AIM.78` | reg_file's enable-switch status bit is fed the switch-press edge pulse en_switch_rise instead of the debounced switch level | 30:survived |  |
| `pmic_top.387.ICS.1` | u_reg_file: .en_switch and .en_switch_rise swapped | 30:killed | 7 testbench checks |
| `pmic_top.388.AIM.194` | The switch-press pulse that restores the host enable is ignored while a debounced OTP or UVLO is live, as if a press should only re-enable a board that is able to start. | 30:survived |  |
| `pmic_top.388.AIM.342` | The switch-press pulse that restores the host enable only reaches reg_file while the supervisor is in S_OFF | 30:survived |  |
| `pmic_top.388.AIM.369` | The switch-press pulse that restores the host enable is ignored while the SCR latch read-back is set, as if a press could not re-enable a latched board | 30:survived |  |
| `pmic_top.388.ICS.1` | u_reg_file: .en_switch_rise and .cp_state swapped | 30:survived |  |
| `pmic_top.389.AIM.104` | The FAULT_FLAGS current-protection status bit is masked by the gate-driver enable, on the idea that the valley comparator only means something while the stage is switching | 30:survived |  |
| `pmic_top.389.AIM.198` | The FAULT_FLAGS current-protection status bit is masked while the modulator PWM is high, on the idea that the valley comparator only means something during low-side conduction. | 30:survived |  |
| `pmic_top.389.AIM.27` | The FAULT_FLAGS register's current-protection bit reports the RUN overcurrent window trip instead of the live synchronised CP comparator | 30:survived |  |
| `pmic_top.389.ICS.1` | u_reg_file: .cp_state and .otp_state swapped | 30:killed | 1 testbench checks |
| `pmic_top.390.AIM.22` | reg_file's over-temperature status bit takes the undebounced OTP flag, unlike the debounced one the supervisor acts on | 30:survived |  |
| `pmic_top.390.AIM.227` | The FAULT_FLAGS over-temperature bit ORs in fault_cause's recorded OTP cause, making the live status flag sticky like the fault record | 30:survived |  |
| `pmic_top.390.AIM.343` | reg_file's over-temperature status bit is gated by the gate-driver enable, as if over-temperature only matters while switching | 30:killed | 1 testbench checks |
| `pmic_top.390.ICS.1` | u_reg_file: .otp_state and .uvlo_state swapped | 30:killed | 2 testbench checks |
| `pmic_top.391.AIM.199` | reg_file's UVLO status bit is masked outside S_SS and S_RUN, copying fault_cause's 'a routine power-down asserts UVLO' capture rule into the live status register. | 30:killed | 1 testbench checks |
| `pmic_top.391.AIM.367` | reg_file's live UVLO status bit is hidden while debounced over-temperature is asserted, as if OTP outranked UVLO in the status register | 30:survived |  |
| `pmic_top.391.AIM.63` | reg_file's UVLO status bit reports the undebounced synchronised UVLO flag instead of the debounced copy the supervisor acts on | 30:survived |  |
| `pmic_top.392.AIM.192` | reg_file's STRIKE_LEVEL telemetry is zeroed once the CPLD's strike latch has tripped, copying fault_LED's 'latch outranks strikes' priority into the register map. strike_counter deliberately keeps the count readable after latching. | 30:killed | 1 testbench checks |
| `pmic_top.392.AIM.62` | reg_file's strike-level status is fed the configured strike limit max_strikes instead of the accumulated strike_level | 30:killed | 3 testbench checks |
| `pmic_top.393.AIM.368` | DUTY_COUNT telemetry is shown only while the gate driver is enabled | 30:survived |  |
| `pmic_top.393.ICS.1` | u_reg_file: .duty_count and .prev_period swapped | 30:killed | 2 testbench checks |
| `pmic_top.394.AIM.362` | PREV_PERIOD telemetry is shown only while the supervisor is in S_RUN, though the measurement is meant to be readable in every state | 30:survived |  |
| `pmic_top.395.AIM.346` | FCOUNT_RUN telemetry is shown only while the supervisor is in S_RUN, though the RUN window count must stay readable after the converter leaves S_RUN. | 30:survived |  |
| `pmic_top.396.AIM.193` | reg_file's FCOUNT_SS telemetry is gated by S_SS, mirroring the way fault_arbiter gates window_trip_SS by its own state. But the soft-start count is meant to stay frozen, and readable, through S_RUN. | 30:survived |  |
| `pmic_top.397.AIM.226` | FAULT_CAUSE is read through a priority encoder that keeps only the highest set cause bit, from reading 'priority is encoded in bit position' as 'report the top cause only', though the record is a one-hot OR accumulation | 30:killed | 1 testbench checks |
| `pmic_top.397.AIM.235` | The one-hot fault-cause record is wired to reg_file bit-reversed, as if bit 0 were the highest-priority cause, so OC appears in the OVP position and OVP in the OC position | 30:killed | 6 testbench checks |
| `pmic_top.397.AIM.365` | FAULT_CAUSE is hidden from the host while the converter is in S_SS or S_RUN, as if the log only mattered after shutdown | 30:killed | 3 testbench checks |
| `pmic_top.398.AIM.233` | The free-running timestamp reaches reg_file with its three bytes in reverse order, so TIME_0 at 0x18 holds the most significant byte instead of the least | 30:killed | 1 testbench checks |
| `pmic_top.398.AIM.73` | reg_file's live TIME registers are fed fault_cause's episode-start snapshot fault_time instead of the free-running timestamp_ms | 30:killed | 13 testbench checks |
| `pmic_top.398.ICS.1` | u_reg_file: .timestamp_ms and .fault_time swapped | 30:killed | 13 testbench checks |
| `pmic_top.399.AIM.216` | reg_file's FAULT_TIME registers are given the age of the episode (timestamp_ms minus the episode-start snapshot) instead of the episode-start time itself, reading 'timestamp of the fault' as 'time since the fault' | 30:survived |  |
| `pmic_top.399.AIM.234` | fault_cause's episode-start time reaches reg_file byte-reversed, so FTIME_0 at 0x1E reports the most significant byte | 30:survived |  |
| `pmic_top.400.ICS.1` | u_reg_file: .fault_reg_read_done and .spi_enable swapped | 30:killed | 117 testbench checks |
| `pmic_top.404.ICS.1` | u_reg_file: .trip_run and .trip_ss swapped | 30:killed | 38 testbench checks |
| `pmic_top.420.AIM.247` | pwm_stats is held in reset whenever the gate driver is disabled, so the duty and period measurements are cleared outside switching. | 30:survived |  |
| `pmic_top.420.AIM.282` | pwm_stats is cleared and held in reset while the CPLD's strike latch is asserted | 30:survived |  |
| `pmic_top.420.AIM.306` | pwm_stats is cleared while the host CONTROL enable is clear, as if a host-disabled converter had no measurements worth keeping | 30:survived |  |
| `pmic_top.420.AIM.341` | pwm_stats is cleared and held in reset throughout the S_HICCUP cool-down, as if the measurements were per-start-up | 30:survived |  |
| `pmic_top.421.AIM.108` | pwm_stats measures the synchronised modulator PWM only while the gate driver is enabled, though its block comment says it runs unconditionally because duty and period matter as much during a fault | 30:survived |  |
| `pmic_top.421.AIM.261` | pwm_stats measures duty and period on the raw asynchronous Osc_in pin instead of the synchronised PWM | 30:survived |  |
| `pmic_top.421.AIM.339` | pwm_stats measures the modulator PWM only in S_SS and S_RUN, as if measurement only mattered while switching. | 30:survived |  |
| `pmic_top.421.AIM.8` | pwm_stats measures the masked PWM_out instead of the synchronised modulator PWM | 30:survived |  |
| `pmic_top.421.AIM.93` | pwm_stats measures the inverted modulator PWM, so DUTY_COUNT reports the low-side (off) time of each cycle instead of the high-side on-time | 30:survived |  |
| `pmic_top.422.ICS.1` | u_pwm_stats: .duty_count and .prev_period swapped | 30:killed | 2 testbench checks |
| `pmic_top.428.AIM.174` | fault_cause is held in reset while the gate driver is disabled, so routine power-downs do not log a fault. This wipes the record on every fault shutdown, which is exactly when it must survive. | 30:killed | 9 testbench checks |
| `pmic_top.428.AIM.249` | The fault record is cleared and held while the CPLD's strike latch is set, as if latching ended the fault episode. | 30:killed | 1 testbench checks |
| `pmic_top.428.AIM.275` | fault_cause is held in reset while debounced UVLO is asserted, as if an input collapse invalidated the fault log | 30:killed | 2 testbench checks |
| `pmic_top.428.AIM.284` | fault_cause is held in reset while debounced over-temperature is asserted, as if a thermal shutdown invalidated the log | 30:killed | 3 testbench checks |
| `pmic_top.428.AIM.307` | fault_cause's record and episode time are cleared whenever the host CONTROL enable is clear | 30:killed | 1 testbench checks |
| `pmic_top.428.AIM.358` | fault_cause is held in reset while the debounced enable switch is off, as if switching the board off ended the fault episode | 30:survived |  |
| `pmic_top.429.AIM.133` | fault_cause's over-temperature input is qualified by the gate-driver enable, meant as 'only faults that interrupted switching', but the supervisor drops En combinationally on OTP itself | 30:killed | 2 testbench checks |
| `pmic_top.429.AIM.293` | fault_cause records over-temperature only when UVLO is not also asserted, as if UVLO outranked OTP in the fault log | 30:survived |  |
| `pmic_top.429.AIM.65` | fault_cause logs over-temperature from the undebounced synchronised OTP flag instead of the debounced copy the supervisor acts on | 30:survived |  |
| `pmic_top.429.ICS.1` | u_fault_cause: .otp_state and .uvlo_state swapped | 30:killed | 4 testbench checks |
| `pmic_top.430.AIM.366` | fault_cause records UVLO only when over-temperature is not also asserted, as if OTP outranked UVLO in the fault log | 30:survived |  |
| `pmic_top.430.AIM.49` | fault_cause logs the undebounced synchronised UVLO flag instead of the debounced copy the supervisor acts on | 30:survived |  |
| `pmic_top.430.ICS.1` | u_fault_cause: .uvlo_state and .latch_state swapped | 30:killed | 3 testbench checks |
| `pmic_top.431.AIM.7` | fault_cause's SCR read-back input is wired to the CPLD's own trip latch_out, so it can no longer tell an external latch from a strike latch | 30:killed | 1 testbench checks |
| `pmic_top.431.AIM.74` | fault_cause infers OVP from the synchronised but undebounced SCR read-back instead of the debounced copy the supervisor and LEDs act on | 30:survived |  |
| `pmic_top.431.ICS.1` | u_fault_cause: .latch_state and .latch_assert swapped | 30:killed | 1 testbench checks |
| `pmic_top.432.AIM.38` | fault_cause's latch_assert input is fed from the debounced SCR read-back instead of the CPLD's own trip latch_out, so the OVP inference (latch set with latch_assert clear) can never be true | 30:killed | 1 testbench checks |
| `pmic_top.432.ICS.1` | u_fault_cause: .latch_assert and .window_trip swapped | 30:killed | 3 testbench checks |
| `pmic_top.433.AIM.191` | fault_cause's RUN overcurrent input is wired to the soft-start window trip, so both of its overcurrent inputs carry window_trip_SS and a RUN window trip is never logged | 30:killed | 4 testbench checks |
| `pmic_top.433.AIM.240` | fault_cause's RUN overcurrent input also takes the soft-start window trip, so a soft-start overcurrent is logged as a RUN overcurrent as well | 30:survived |  |
| `pmic_top.433.AIM.51` | fault_cause logs the overcurrent cause from the live synchronised CP comparator instead of fault_arbiter's RUN window trip, so a single valley-current excursion counts as an overcurrent fault | 30:survived |  |
| `pmic_top.433.ICS.1` | u_fault_cause: .window_trip and .window_trip_SS swapped | 30:survived |  |
| `pmic_top.434.AIM.47` | fault_cause's soft-start overcurrent cause is fed from the RUN window trip, so an overcurrent hiccup out of S_SS is not logged | 30:survived |  |
| `pmic_top.434.ICS.1` | u_fault_cause: .window_trip_SS and .ss_active swapped | 30:killed | 1 testbench checks |
| `pmic_top.435.AIM.111` | fault_cause's 'converter running' capture scope also covers S_HICCUP, as if the hiccup cool-down were part of the operating episode | 30:killed | 1 testbench checks |
| `pmic_top.435.AIM.41` | fault_cause's episode scope is wired to hiccup_active instead of ss_active, so it counts S_HICCUP as running and leaves S_SS out | 30:killed | 1 testbench checks |
| `pmic_top.435.AIM.91` | fault_cause's 'converter running' scope takes soft_start's SS_done ('ramp finished') instead of the supervisor's ss_active ('in S_SS'), so faults during the ramp are outside the episode | 30:killed | 1 testbench checks |
| `pmic_top.435.ICS.1` | u_fault_cause: .ss_active and .run_active swapped | 30:survived |  |
| `pmic_top.436.AIM.24` | fault_cause's capture gate takes the gate-driver enable En as 'running' instead of the supervisor's run_active, so a hard fault in S_RUN is never logged | 30:killed | 4 testbench checks |
| `pmic_top.436.AIM.72` | fault_cause's capture gate takes the qualified PGOOD as 'running' instead of run_active, so a fault in S_RUN before PGOOD has qualified, or during a rail dip, is not logged | 30:killed | 5 testbench checks |
| `pmic_top.436.ICS.1` | u_fault_cause: .run_active and .fault_reg_read_done swapped | 30:killed | 8 testbench checks |
| `pmic_top.437.AIM.115` | fault_cause's clear-on-read also fires on spi_abort, as if any transaction that ended unvalidated also closed the fault-log read window, so a failed write wipes the fault record and its start time | 30:survived |  |
| `pmic_top.437.AIM.123` | fault_cause's clear-on-read is also required to come from a CRC-validated transaction, as if the destructive clear needed write-style validation, though reads never produce integrity_ok | 30:killed | 6 testbench checks |
| `pmic_top.437.AIM.124` | fault_cause's record is cleared when any read transaction starts (rd_first) as well as after 0x20 is read, taking 'clear on read' to mean 'clear when a read begins' | 30:killed | 9 testbench checks |
| `pmic_top.437.AIM.160` | fault_cause's record is also cleared by a fresh press of the enable switch, taking an 'episode' to mean one power-on run instead of one host read window | 30:survived |  |
| `pmic_top.437.AIM.196` | fault_cause's clear-on-read is suppressed while the converter is in S_SS or S_RUN, meant to avoid wiping an episode still in progress. The record and its fault_time then survive a host read that should close the read window. | 30:killed | 4 testbench checks |
| `pmic_top.437.AIM.228` | The fault record is also cleared by a write to FAULT_CAUSE (0x1D), applying the write-1-to-clear convention to a register that is read-only and clears on read | 30:survived |  |
| `pmic_top.437.AIM.340` | fault_cause's record is also cleared when the hiccup cool-down finishes, as if the retry started a new fault episode, instead of only after the host reads 0x20 | 30:killed | 3 testbench checks |
| `pmic_top.438.AIM.143` | fault_cause's episode-start snapshot is wired to its own fault_time output instead of the free-running timestamp_ms, a slip between the two adjacent TIMESTAMP_W ports, so the snapshot just reloads the cleared value | 30:killed | 1 testbench checks |
| `pmic_top.453.CST.1` | 1'b0 -> 1'b1 | 30:survived |  |
| `pmic_top.454.CST.1` | 1'b1 -> 1'b0 | 30:survived |  |
| `pmic_top.455.STK.1` | trip_run stuck at all-zeros (was 'TRIP_W'(TRIP_RUN_DEFAULT)') | 30:survived |  |
| `pmic_top.455.STK.2` | trip_run stuck at all-ones (was 'TRIP_W'(TRIP_RUN_DEFAULT)') | 30:survived |  |
| `pmic_top.455.VNG.1` | trip_run inverted (was 'TRIP_W'(TRIP_RUN_DEFAULT)') | 30:survived |  |
| `pmic_top.456.STK.1` | trip_ss stuck at all-zeros (was 'TRIP_W'(TRIP_SS_DEFAULT)') | 30:survived |  |
| `pmic_top.456.STK.2` | trip_ss stuck at all-ones (was 'TRIP_W'(TRIP_SS_DEFAULT)') | 30:survived |  |
| `pmic_top.456.VNG.1` | trip_ss inverted (was 'TRIP_W'(TRIP_SS_DEFAULT)') | 30:survived |  |
| `pmic_top.457.STK.1` | max_strikes stuck at all-zeros (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)') | 30:survived |  |
| `pmic_top.457.STK.2` | max_strikes stuck at all-ones (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)') | 30:survived |  |
| `pmic_top.457.VNG.1` | max_strikes inverted (was 'STRIKE_W'(MAX_STRIKES_DEFAULT)') | 30:survived |  |
| `pmic_top.458.STK.1` | max_on_limit stuck at all-zeros (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)') | 30:survived |  |
| `pmic_top.458.STK.2` | max_on_limit stuck at all-ones (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)') | 30:survived |  |
| `pmic_top.458.VNG.1` | max_on_limit inverted (was 'ON_TIME_W'(MAX_ON_COUNTS_DEFAULT)') | 30:survived |  |
| `pmic_top.459.STK.1` | hiccup_base stuck at all-zeros (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)') | 30:survived |  |
| `pmic_top.459.STK.2` | hiccup_base stuck at all-ones (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)') | 30:survived |  |
| `pmic_top.459.VNG.1` | hiccup_base inverted (was 'HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS)') | 30:survived |  |
| `pmic_top.460.STK.1` | cycles_per_step stuck at all-zeros (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)') | 30:survived |  |
| `pmic_top.460.STK.2` | cycles_per_step stuck at all-ones (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)') | 30:survived |  |
| `pmic_top.460.VNG.1` | cycles_per_step inverted (was 'CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT)') | 30:survived |  |
| `pmic_top.461.STK.1` | clean_run_target stuck at all-zeros (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)') | 30:survived |  |
| `pmic_top.461.STK.2` | clean_run_target stuck at all-ones (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)') | 30:survived |  |
| `pmic_top.461.VNG.1` | clean_run_target inverted (was 'CLEAN_RUN_W'(CLEAN_RUN_CYCLES)') | 30:survived |  |
| `pmic_top.469.AIM.102` | pgood_gen's qualifying delay is converted with ms_to_clks, as for the debouncers, although pgood_gen counts switching cycles, so the 9 ms qualification becomes 450000 PWM cycles (about 1 s) | 30:killed | 5 testbench checks |
| `pmic_top.469.AIM.130` | pgood_gen's qualifying count is set to 2**PGOOD_DELAY_W, following the package's out-of-date note that the counter saturates at all-ones, instead of PGOOD_DELAY_CYCLES | 30:killed | 1 testbench checks |
| `pmic_top.469.AIM.17` | PGOOD_comp is debounced before pgood_gen, so the deassert the header requires to be immediate is delayed by the debounce release time | 30:killed | 5 testbench checks |
| `pmic_top.469.AIM.230` | pgood_gen's qualifying count is given the delay in milliseconds (PGOOD_DELAY_MS = 9) where it expects switching cycles, so a unit conversion is left out | 30:killed | 3 testbench checks |
| `pmic_top.469.AIM.237` | run_active is retimed through a flop before pgood_gen to break the supervisor-to-PGOOD path, so the power-good qualifier lags the FSM by a clock | 30:killed | 2 testbench checks |
| `pmic_top.471.AIM.205` | pgood_gen gets the inverted modulator PWM, so it counts its qualifying cycles at high-side turn-on (the cycle boundary fault_arbiter uses) instead of at the end of each pulse | 30:survived |  |
| `pmic_top.471.AIM.262` | pgood_gen counts qualifying switching cycles on the raw asynchronous Osc_in pin instead of the synchronised PWM | 30:survived |  |
| `pmic_top.471.AIM.90` | pgood_gen counts its qualifying switching cycles on falling edges of the masked gate PWM_out instead of the synchronised modulator PWM | 30:survived |  |
| `pmic_top.471.ICS.1` | u_pgood_gen: .pwm_sync and .pgood_comp swapped | 30:killed | 5 testbench checks |
| `pmic_top.472.AIM.150` | The output-rail window comparator is taken as an active-low power-fail output, so pgood_gen is handed its inverted synchronised level | 30:killed | 5 testbench checks |
| `pmic_top.472.AIM.201` | pgood_gen treats a live valley-current comparator as 'rail not good', so any CP_trig assertion in S_RUN clears the power-good qualification | 30:survived |  |
| `pmic_top.472.AIM.301` | pgood_gen's rail-in-window input is also masked by the debounced input UVLO, as if an input-rail collapse had to drop power-good itself. | 30:survived |  |
| `pmic_top.472.ICS.1` | u_pgood_gen: .pgood_comp and .run_active swapped | 30:survived |  |
| `pmic_top.473.AIM.141` | pgood_gen's 'regulating' qualifier is also ANDed with the gate-driver enable, as if PGOOD had to drop with the combinational fault gating of En rather than when the supervisor leaves S_RUN | 30:survived |  |
| `pmic_top.473.AIM.18` | pgood_gen is qualified on the gate-driver enable En instead of run_active, so soft-start counts as running | 30:survived |  |
| `pmic_top.473.AIM.188` | pgood_gen's 'regulating' qualifier also drops on the RUN window trip. The aim is to hand the rail back the moment an overcurrent is detected, but PGOOD should follow the supervisor's exit from S_RUN. | 30:survived |  |
| `pmic_top.473.AIM.202` | pgood_gen is qualified on S_RUN with no strikes outstanding, as if the housekeeping rail must not be handed to a converter still proving itself after a hiccup | 30:survived |  |
| `pmic_top.473.AIM.294` | pgood_gen is qualified on S_SS as well as S_RUN, as if the rail should be handed over as soon as it is in window during soft start | 30:survived |  |
| `pmic_top.473.AIM.303` | pgood_gen's 'regulating' qualifier also holds through the hiccup cool-down, as if the rail were still good while cooling | 30:killed | 2 testbench checks |
| `pmic_top.473.AIM.32` | pgood_gen is qualified on soft_start's SS_done ('ramp finished') instead of the supervisor's run_active | 30:killed | 2 testbench checks |
| `pmic_top.483.AIM.134` | The fault-log timebase prescaler is set with ms_to_sw_cycles(1) instead of the clk-based package value. The timestamp counts clk ticks, so a 'millisecond' tick comes every 450 clocks (9 us) instead of every 50000. | 30:killed | 1 testbench checks |
| `pmic_top.483.AIM.210` | The timestamp prescaler is handed PRESCALE_VAL minus one, an off-by-one 'fix' made at the call site although timestamp already compares its prescaler with PRESCALE_VAL-1 | 30:survived |  |
| `pmic_top.485.AIM.153` | The fault-log timestamp is held in reset whenever the gate driver is disabled, reading 'time since start of convertor' as time since the converter was enabled, though the timestamp must free-run in every state and be cleared only by rst_n | 30:killed | 5 testbench checks |
| `pmic_top.485.AIM.165` | The fault-log timestamp is restarted each time the host finishes reading the fault record (fault_reg_read_done), taking the timestamp to be time since the last episode, though it must free-run from rst_n | 30:survived |  |
| `pmic_top.485.AIM.248` | The fault-log timestamp is also held in reset while the CPLD's strike latch is set, as if a latched-off board had no further need of time. | 30:survived |  |
| `pmic_top.485.AIM.280` | The fault-log timestamp is restarted by a fresh press of the enable switch | 30:survived |  |
| `pmic_top.485.AIM.309` | The fault-log timestamp restarts whenever the host CONTROL enable is clear, though it must free-run from rst_n | 30:killed | 5 testbench checks |
| `pmic_top.485.AIM.364` | The fault-log timestamp is restarted during every hiccup cool-down, as if each hiccup began a new time base | 30:survived |  |
| `pmic_top.491.AIM.135` | The Red_LED1 strike blink half-period is sized in switching cycles (ms_to_sw_cycles(125)), to match the clean-run window it was chosen against. But fault_LED's blink counter counts clk ticks, so it gets 56250 clocks (about 1.1 ms) instead of 125 ms. | 30:survived |  |
| `pmic_top.491.AIM.197` | fault_LED's blink half-period is overridden with the full 250 ms period of the intended 4 Hz blink, so the period is mistaken for the half-period. | 30:killed | 1 testbench checks |
| `pmic_top.492.AIM.208` | fault_LED is held in reset while the debounced enable switch is off, as if a switched-off board should show a dark front panel. The LEDs must show what is wrong now, in every state. | 30:killed | 5 testbench checks |
| `pmic_top.492.AIM.273` | fault_LED is held in reset while the CPLD's strike latch is set, as if latching ended the indication | 30:killed | 1 testbench checks |
| `pmic_top.492.AIM.308` | fault_LED is held in reset while the host CONTROL enable is clear, so the indicators go dark on a host disable | 30:killed | 1 testbench checks |
| `pmic_top.493.AIM.175` | fault_LED's over-temperature input is gated by 'converter running' like fault_cause's capture gate, though the LEDs show what is wrong now and must light in any state | 30:killed | 3 testbench checks |
| `pmic_top.493.AIM.363` | fault_LED shows over-temperature only when UVLO is not also asserted, so UVLO outranks OTP on the indicators | 30:killed | 2 testbench checks |
| `pmic_top.493.AIM.66` | fault_LED's over-temperature indication is fed the undebounced synchronised OTP flag instead of the debounced one | 30:killed | 3 testbench checks |
| `pmic_top.493.ICS.1` | u_fault_LED: .otp_state and .uvlo_state swapped | 30:killed | 4 testbench checks |
| `pmic_top.494.AIM.186` | fault_LED's UVLO indication is masked unless the converter is in S_SS or S_RUN. This borrows fault_cause's 'a routine power-down asserts UVLO' capture rule, but the LEDs must show what is wrong now, in every state. | 30:killed | 4 testbench checks |
| `pmic_top.494.AIM.292` | fault_LED shows input undervoltage only when no over-temperature is present, so over-temperature outranks UVLO on the indicators | 30:killed | 2 testbench checks |
| `pmic_top.494.AIM.3` | fault_LED's UVLO indication is fed from the undebounced synchronised UVLO flag instead of the debounced copy the supervisor acts on | 30:killed | 3 testbench checks |
| `pmic_top.494.ICS.1` | u_fault_LED: .uvlo_state and .latch_state swapped | 30:killed | 4 testbench checks |
| `pmic_top.495.AIM.67` | fault_LED's latch indication takes the CPLD's own trip latch_out instead of the SCR read-back, so an external (OVP) latch trip is not shown | 30:killed | 2 testbench checks |
| `pmic_top.495.AIM.79` | fault_LED's latch indication is fed the synchronised but undebounced SCR read-back instead of the debounced copy | 30:killed | 1 testbench checks |
| `pmic_top.495.ICS.1` | u_fault_LED: .latch_state and .latch_assert swapped | 30:survived |  |
| `pmic_top.496.AIM.68` | fault_LED's latch_assert input is fed the debounced SCR read-back instead of strike_counter's latch_out, so the CPLD's own strike latch is not shown until the SCR read-back follows | 30:survived |  |
| `pmic_top.496.ICS.1` | u_fault_LED: .latch_assert and .ss_active swapped | 30:killed | 2 testbench checks |
| `pmic_top.497.AIM.164` | fault_LED shows outstanding strikes only while the supervisor is in S_RUN, taking 'blink through the clean-run window' to mean only that, so Red_LED1 does not blink during the hiccup cool-down or the soft-start retry | 30:survived |  |
| `pmic_top.497.AIM.217` | fault_LED's 'strikes outstanding' is taken to mean strikes remaining before the latch (max_strikes - strike_level) instead of strikes accumulated | 30:killed | 1 testbench checks |
| `pmic_top.497.AIM.53` | fault_LED's strikes-outstanding input is wired to the configured strike limit max_strikes instead of the accumulated strike_level | 30:killed | 1 testbench checks |
| `pmic_top.498.AIM.189` | The overcurrent window trips are folded into fault_LED's running indication, a second path that fault_LED's header deliberately leaves out because the supervisor's state change already turns off the green LED. | 30:killed | 1 testbench checks |
| `pmic_top.498.AIM.204` | fault_LED's running indication is suppressed while strikes are outstanding, so Green_LED is not lit together with the blinking Red_LED1 during the clean-run window | 30:killed | 2 testbench checks |
| `pmic_top.498.AIM.40` | fault_LED's soft-start input is wired to soft_start's SS_done ('ramp finished') instead of the supervisor's ss_active ('in S_SS') | 30:killed | 2 testbench checks |
| `pmic_top.498.AIM.55` | fault_LED's soft-start input is wired to hiccup_active, so the green 'running' LED covers the hiccup cool-down instead of soft start | 30:killed | 2 testbench checks |
| `pmic_top.498.ICS.1` | u_fault_LED: .ss_active and .run_active swapped | 30:survived |  |
| `pmic_top.499.AIM.361` | fault_LED's running input also counts soft start, so the green LED is lit during the ramp as well as in S_RUN | 30:survived |  |
| `pmic_top.499.AIM.54` | fault_LED's running input takes the qualified PGOOD instead of run_active, so the green LED treats 'rail in regulation' as 'running' | 30:killed | 2 testbench checks |
| `pmic_top.499.ICS.1` | u_fault_LED: .run_active and .pgood swapped | 30:killed | 2 testbench checks |
| `pmic_top.500.AIM.6` | fault_LED's power-good input is wired to the synchronised comparator instead of the qualified PGOOD | 30:survived |  |
| `pmic_top.501.ICS.1` | u_fault_LED: .Green_LED and .pgood_LED swapped | 30:killed | 3 testbench checks |
| `pmic_top.502.ICS.1` | u_fault_LED: .pgood_LED and .Red_LED1 swapped | 30:killed | 4 testbench checks |
| `pmic_top.503.ICS.1` | u_fault_LED: .Red_LED1 and .Red_LED2 swapped | 30:killed | 5 testbench checks |
| `pmic_top.504.ICS.1` | u_fault_LED: .Red_LED2 and .Red_LED3 swapped | 30:killed | 4 testbench checks |
| `pmic_top.526.AIM.109` | The housekeeping changeover drive is held on for one extra clock after PGOOD drops, ORed with the registered pgood_LED copy as a glitch hold-off, so the hand-back is no longer immediate | 30:killed | 1 testbench checks |
| `pmic_top.526.AIM.302` | The housekeeping changeover drive is dropped whenever the CPLD's strike latch is set, as if a latched board should hand back the supply regardless of PGOOD | 30:survived |  |
| `pmic_top.526.AIM.31` | switch_supply is driven from the registered pgood_LED indicator copy instead of PGOOD itself, adding a clock to the changeover hand-back | 30:killed | 1 testbench checks |
| `pmic_top.526.AIM.43` | The housekeeping changeover drive is gated by the gate-driver enable as well as PGOOD, so it no longer carries the same value as PGOOD | 30:killed | 1 testbench checks |
| `pmic_top.526.AIM.5` | switch_supply follows the raw synchronised output comparator instead of the qualified PGOOD from pgood_gen | 30:killed | 1 testbench checks |
| `pmic_top.526.STK.1` | switch_supply stuck at all-zeros (was 'PGOOD') | 30:killed | 2 testbench checks |
| `pmic_top.526.STK.2` | switch_supply stuck at all-ones (was 'PGOOD') | 30:killed | 2 testbench checks |
| `pmic_top.526.VNG.1` | switch_supply inverted (was 'PGOOD') | 30:killed | 3 testbench checks |
