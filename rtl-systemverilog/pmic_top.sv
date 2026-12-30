/*

# Filename:         pmic_top.sv

# File Description: Top level of the CPLD supervisor. Instantiates the reset
#                    synchroniser and one input synchroniser per asynchronous
#                    pin, then wires the supervisor FSM to the soft-start
#                    ramp, per-cycle PWM mask, rolling fault window, hiccup
#                    cool-down, strike counter and power-good generator.
#
#                    All clock domain crossing lives here: every signal from
#                    the analog side is comparator output with no relation to
#                    clk, and no submodule sees a raw pin. Each asynchronous
#                    input is synchronised once and the result distributed.
#
#                    OTP, UVLO, latch_stat and the enable switch pass
#                    through input_debounce between the synchroniser and
#                    the supervisor. CP_trig does not: fault_arbiter's
#                    rolling window already provides the duration filter.
#                    PGOOD_comp does not either: pgood_gen's deassert is
#                    immediate by design so the rail hands back before the
#                    output collapses.
#
#                    TELEMETRY_EN selects the host-facing blocks in or out:
#                    SPI slave, register file, fault log, timestamp and PWM
#                    statistics, with the SPI line synchronisers and filters
#                    that exist only for them. With it 0 the control path runs
#                    on the package defaults - the same values reg_file resets
#                    to - so a disabled build behaves exactly as an enabled one
#                    the host never writes. The Silicluster submission is the
#                    enabled build; the disabled build only costs the telemetry.
#
#                    ---- Behaviour at the pins ----
#                    Times are for the 50 MHz clock, the 450 kHz modulator and
#                    the package defaults; a host may move the ones marked (w).
#
#                    Reset. rst_n_pin low clears every output at once. It is
#                    also the protection latch's drain button, so the SCR and
#                    latch_out always clear together. After release the fault
#                    flags read as faulted and the switch as off until each
#                    has qualified, so with the switch already on the converter
#                    starts about 20 ms after reset.
#
#                    Start. With the switch on, the host enable set and OTP,
#                    UVLO and the latch clear, En rises and soft start widens
#                    the on-time ceiling from 12 to 83 clocks (w), one clock
#                    every 16 switching cycles (w), about 2.5 ms in all.
#
#                    Gate. PWM_out is Osc_in three clocks later, cut to the
#                    ceiling plus one clock. It is never longer than the
#                    modulator's pulse. It keeps following Osc_in while the
#                    converter is off: En is what stops the power stage.
#
#                    Stop. En falls once OTP_trig, UVLO_trig or latch_stat has
#                    been high for 1 ms, once the switch has been low for
#                    20 ms, or when a valid SPI frame disables the converter.
#                    It restarts through soft start when the cause has gone.
#
#                    Overcurrent. CP_trig is sampled once per switching cycle.
#                    12 faulted cycles of the last 16 in S_RUN (w), or 28 of
#                    32 in soft start (w), drop En for a cool-down of 10 ms
#                    after the first strike and 20 ms after the second (w),
#                    then soft start runs again. The third strike (w) raises
#                    latch_out instead, and only reset clears it. One second of
#                    fault-free S_RUN (w) clears the strikes; switching off or
#                    a host disable does not.
#
#                    Power good. PGOOD and switch_supply rise after 9 ms of
#                    good PGOOD_comp in S_RUN. They fall two clocks after
#                    PGOOD_comp does, or as soon as S_RUN is left.
#
#                    Indicators. Green_LED is lit in soft start and S_RUN with
#                    no fault live. Red_LED1 is solid on a latched trip and
#                    blinks, 125 ms on and 125 ms off, while strikes are
#                    outstanding; it can be lit together with Green_LED.

# Global variables: None

*/
`timescale 1ns/1ps
`default_nettype none

module pmic_top #(
    // TELEMETRY_EN: 1 builds the SPI host interface, register file, fault log,
    //               timestamp and PWM statistics; 0 leaves them out and ties the
    //               control values to their package defaults. A generate
    //               condition, so sv2v and synthesis see only one configuration.
    parameter bit TELEMETRY_EN = 1'b1
) (
    // ---- clock and reset ----
    input  wire logic clk,          // Clk_Ext, 50 MHz external oscillator
    input  wire logic rst_n_pin,    // asynchronous external reset, active low; also drains the SCR latch

    // ---- SPI pins: mode 0, 4-wire, a separate data line each way ----
    input  wire logic SCK,          // SPI clock from the master, idles low
    input  wire logic CS_n,         // SPI chip select, active low
    input  wire logic MOSI,          // SPI data in, master to supervisor
    output logic      MISO,          // SPI data out, supervisor to master; low outside read data

    // ---- asynchronous inputs from the analog side ----
    input  wire logic Osc_in,       // Master_PWM from the analog modulator, 450 kHz
    input  wire logic CP_trig,      // valley-current comparator, high = overcurrent
    input  wire logic OTP_trig,     // over-temperature comparator, high = too hot
    input  wire logic UVLO_trig,    // input undervoltage lockout comparator, high = input too low
    input  wire logic latch_stat,   // SCR protection latch, read back, high = tripped
    input  wire logic PGOOD_comp,   // output rail comparator, high = rail good
    input  wire logic en_from_switch, // Enable switch operated by the user, high = on

    // ---- outputs ----
    output logic PWM_out,      // masked PWM to the LM5106 IN pin
    output logic En,           // LM5106 enable driven by the supervisor FSM
    output logic PGOOD,        // supply changeover and telemetry
    output logic latch_out,    // CPLD-driven trip into the shared latch
    output logic switch_supply, // NPN drive for the housekeeping rail changeover
    // ---- indicators ----
    output logic Green_LED,  // running, no fault present
    output logic pgood_LED,  // output rail in regulation
    output logic Red_LED1,   // latched trip (solid) or strikes outstanding (blink)
    output logic Red_LED2,   // over-temperature
    output logic Red_LED3    // input undervoltage
);

import pmic_types_pkg::*;


// ---- reset synchronisation ----
// rst_n: reset for every flop in the design. Falls with rst_n_pin at once and
//        rises on a clock edge, two clocks after the pin.
logic rst_n;
reset_sync rst_sync (.clk(clk), .rst_n_enter(rst_n_pin), .rst_n_exit(rst_n));

// ---- synchronised copies of the asynchronous inputs ----
// <name>_sync: the pin of that name two clocks later. Osc_sync, CP_sync and
//              PGOOD_comp_sync are used as they are; the rest are debounced.
logic  en_from_switch_sync, Osc_sync, CP_sync, OTP_sync, UVLO_sync, latch_stat_sync, PGOOD_comp_sync;
// SPI lines, synchronised. Driven only with TELEMETRY_EN.
logic sck_sync,  cs_n_sync,  mosi_sync;


// ============================================================
// Input synchronisers
// ============================================================
// Every asynchronous pin is synchronised once, here. The fault inputs reset to
// their FAULT level (RESET_VALUE 1), so the supervisor assumes the worst until
// a real reading arrives. The modulator, PGOOD_comp and the switch reset low:
// no pulse, rail not good, converter off.

input_sync u_osc_sync (.clk(clk), .rst_n(rst_n), .async_in(Osc_in), .sync_out(Osc_sync));
input_sync #(.RESET_VALUE(1'b1)) u_cp_sync (.clk(clk), .rst_n(rst_n), .async_in(CP_trig), .sync_out(CP_sync));
input_sync #(.RESET_VALUE(1'b1)) u_otp_sync (.clk(clk), .rst_n(rst_n), .async_in(OTP_trig), .sync_out(OTP_sync));
input_sync #(.RESET_VALUE(1'b1)) u_uvlo_sync (.clk(clk), .rst_n(rst_n), .async_in(UVLO_trig), .sync_out(UVLO_sync));
input_sync #(.RESET_VALUE(1'b1)) u_latch_stat_sync (.clk(clk), .rst_n(rst_n), .async_in(latch_stat), .sync_out(latch_stat_sync));
input_sync u_pgood_comp_sync(.clk(clk), .rst_n(rst_n), .async_in(PGOOD_comp), .sync_out(PGOOD_comp_sync));
input_sync u_en_from_switch_sync  (.clk(clk), .rst_n(rst_n), .async_in(en_from_switch), .sync_out(en_from_switch_sync));

// ============================================================
// SPI line synchronisers, built only with TELEMETRY_EN
// ============================================================
// Reset values are each line's IDLE level: CS idles high, Mode 0 SCK idles low,
// MOSI idles low. Resetting to the wrong level manufactures an edge on the first
// clock after reset.

if (TELEMETRY_EN) begin : g_spi_sync

    input_sync                      u_sck_sync  (.clk(clk), .rst_n(rst_n), .async_in(SCK),  .sync_out(sck_sync));
    input_sync #(.RESET_VALUE(1'b1)) u_cs_sync  (.clk(clk), .rst_n(rst_n), .async_in(CS_n), .sync_out(cs_n_sync));
    input_sync                      u_mosi_sync (.clk(clk), .rst_n(rst_n), .async_in(MOSI), .sync_out(mosi_sync));

end


// ---- debounced and filtered inputs ----
// <name>_db: the level the supervisor, the LEDs and the telemetry all act on
logic en_from_switch_sync_db;
logic OTP_sync_db;
logic UVLO_sync_db;
logic latch_stat_sync_db;
// SPI lines after the glitch filter. Driven only with TELEMETRY_EN.
logic sck_filt,  cs_n_filt,  mosi_filt;

// ============================================================
// Input debouncers
// ============================================================
// The enable switch is debounced symmetric and long, 20 ms each way: mechanical
// contacts bounce on make and break alike. It resets low, since fail-safe for
// an enable is off. OTP, UVLO and latch_stat take the module's asymmetric
// defaults, 1 ms to assert and 200 us to release, and reset to FAULT.

input_debounce #(.ASSERT_CLKS (ms_to_clks(20)),
                 .RELEASE_CLKS(ms_to_clks(20)),
                 .RESET_VALUE (1'b0))
u_en_from_switch_db (.clk(clk), .rst_n(rst_n),
                         .flag_in(en_from_switch_sync),
                         .flag_out(en_from_switch_sync_db));
input_debounce u_OTP_sync_db (.clk(clk), .rst_n(rst_n), .flag_in(OTP_sync), .flag_out(OTP_sync_db));
input_debounce u_UVLO_sync_db (.clk(clk), .rst_n(rst_n), .flag_in (UVLO_sync), .flag_out(UVLO_sync_db));
input_debounce u_latch_stat_sync_db (.clk(clk), .rst_n(rst_n), .flag_in(latch_stat_sync), .flag_out(latch_stat_sync_db));


// ============================================================
// SPI glitch filters, built only with TELEMETRY_EN
// ============================================================
// input_debounce instanced SYMMETRIC and SHORT, which is a different regime from
// the fault flags it was written for. The symmetry is the critical part: spi_slave
// samples MOSI on an edge derived from SCK, so unequal delay between the two
// shifts the data relative to the clock it is sampled against. All three
// instances must therefore carry IDENTICAL parameters - any future retune of the
// fault-flag instances must not be copied here.
//
// 8 clocks is 160 ns at 50 MHz: far longer than the tens of ns a switch-node edge
// couples in, far shorter than the 500 ns SCK half-period at 1 MHz. Noise lasting
// longer than the window is not a glitch and is not this layer's job: on a write,
// CRC-8 in spi_slave catches it and the frame is discarded. A read carries no
// CRC, so there the host has to judge the data itself.

if (TELEMETRY_EN) begin : g_spi_filt

    input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b0))
        u_sck_filt  (.clk(clk), .rst_n(rst_n), .flag_in(sck_sync),  .flag_out(sck_filt));

    input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b1))
        u_cs_filt   (.clk(clk), .rst_n(rst_n), .flag_in(cs_n_sync), .flag_out(cs_n_filt));

    input_debounce #(.ASSERT_CLKS(SPI_FILTER_CLKS), .RELEASE_CLKS(SPI_FILTER_CLKS), .RESET_VALUE(1'b0))
        u_mosi_filt (.clk(clk), .rst_n(rst_n), .flag_in(mosi_sync), .flag_out(mosi_filt));

end

   
// ---- supervisor, protection and ramp signals ----

// ss_active, run_active, hiccup_active: supervisor in S_SS, S_RUN, S_HICCUP;
//                                       at most one is high, none in S_OFF
// hiccup_done: the cool-down has elapsed, from hiccup_timer
// SS_done:     the ramp has reached its ceiling, from soft_start
logic ss_active, run_active, hiccup_active, hiccup_done, SS_done;
// window_trip, window_trip_SS: overcurrent window exceeded in S_RUN / in S_SS
logic window_trip, window_trip_SS;
// strike_level: hiccups since the last clean run; doubles each cool-down
logic [STRIKE_W-1:0]strike_level;
// max_on_counts: present on-time ceiling in clocks, soft_start to pwm_mask
logic [ON_TIME_W-1:0] max_on_counts;

// ---- telemetry signals, driven only with TELEMETRY_EN ----

// duty_count, prev_period: last measured high time and period of the modulator,
//                          each one below the true clock count (pwm_stats)
logic [CNT_W-1:0] duty_count;
logic [CNT_W-1:0] prev_period;
// timestamp_ms: milliseconds since reset; free-running, wraps after 4.66 hours
logic [TIMESTAMP_W-1:0] timestamp_ms;
// fault_time: timestamp_ms at the first fault of an episode. An episode runs
//             from one host read of the fault record to the next.
logic [TIMESTAMP_W-1:0]   fault_time;


// ---- status read by reg_file ----

// sup_state: present supervisor state. Also the lock on the registers that may
//            change only in S_OFF.
state_t sup_state;
// fault_count_run, fault_count_ss: faulted cycles now in each overcurrent window
logic [$clog2(WINDOW_RUN+1)-1:0] fault_count_run;
logic [$clog2(WINDOW_SS+1)-1:0]  fault_count_ss;
// en_switch_rise: one-clk pulse when the debounced switch turns on
logic en_switch_rise;
// fault_reg: fault causes since the last host read, one bit per cause
logic [FAULT_CAUSE_W-1:0] fault_reg;
// fault_reg_read_done: one-clk pulse from reg_file once the host has read 0x20,
//                      the last byte of the fault record; clears the record
logic fault_reg_read_done;

   

// ---- host access port between spi_slave and reg_file ----
logic [6:0] spi_addr;           // register address, steps by one per data byte
logic       spi_wr_en;          // one-clk pulse: stage spi_wdata at spi_addr
logic [7:0] spi_wdata;          // write data byte
logic [7:0] spi_rdata;          // register at spi_addr, combinational
logic       spi_rd_first;       // first byte of a read is loading: snapshot the time
logic       spi_rd_byte_done;   // a read data byte has been clocked out
logic       spi_integrity_ok;   // write frame valid: commit what was staged
logic       spi_abort;          // write frame invalid: discard what was staged
logic       sdio_out, sdio_oe;   // MISO data, and high only while it is read data


// ---- control values ----
// From reg_file, already clamped to their safe range, or tied to the package
// defaults without telemetry.
// spi_enable:       host enable, ANDed with the switch in the supervisor
// trip_run:         faulted cycles that trip the S_RUN window
// trip_ss:          faulted cycles that trip the S_SS window
// max_strikes:      hiccup entry that raises latch_out
// max_on_limit:     on-time ceiling the ramp ends at, in clocks
// hiccup_base:      cool-down before strike doubling, in clocks
// cycles_per_step:  switching cycles per ramp step
// clean_run_target: fault-free cycles in S_RUN that clear the strikes
logic                     spi_enable;
logic [TRIP_W-1:0]        trip_run;
logic [TRIP_W-1:0]        trip_ss;
logic [STRIKE_W-1:0]      max_strikes;
logic [ON_TIME_W-1:0]     max_on_limit;
logic [HICCUP_BASE_W-1:0] hiccup_base;
logic [CYC_STEP_W-1:0]    cycles_per_step;
logic [CLEAN_RUN_W-1:0]   clean_run_target;


// en_from_switch_sync_db_d: en_from_switch_sync_db one clock earlier
logic en_from_switch_sync_db_d;

// Edge detect on the debounced switch. Its only consumer is reg_file, which
// re-asserts spi_enable on a fresh switch press, so it goes with telemetry. The
// user at the board can therefore always override a host disable, by switching
// off and on again.
if (TELEMETRY_EN) begin : g_en_switch_edge

    always_ff @(posedge clk or negedge rst_n) begin

        /*
        Purpose: Stores delayed copy of en_from_switch_sync_db for edge detection
        */

        if(!rst_n)begin

            en_from_switch_sync_db_d <= 0;

        end

        else begin

            en_from_switch_sync_db_d <= en_from_switch_sync_db;

        end

    end

    always_comb begin

        /*
        Purpose: Edge detection on the physical enable switch signal synced and debounced
        */

        en_switch_rise = ~en_from_switch_sync_db_d & en_from_switch_sync_db;

    end

end
// ============================================================
// Supervisor FSM
// ============================================================
// Decides when the power stage may run. It sees only debounced flags. latch_out
// comes back in as latch_assert, so the converter stops on the strike latch at
// once instead of waiting for the SCR to be read back on latch_stat.

supervisor u_supervisor ( .clk(clk),
                        .SS_done(SS_done),
                        .rst_n(rst_n),
                        .en_SW(en_from_switch_sync_db),
                        .spi_enable(spi_enable),
                        .latch_state(latch_stat_sync_db),
                        .OTP(OTP_sync_db),
                        .window_trip_SS(window_trip_SS),
                        .window_trip(window_trip),
                        .latch_assert(latch_out),
                        .UVLO(UVLO_sync_db),
                        .hiccup_done(hiccup_done),
                        .en(En),
                        .ss_active(ss_active),
                        .run_active(run_active),
                        .hiccup_active(hiccup_active),
                        .state_out(sup_state)
                        );


// ============================================================
// Protection
// ============================================================
// Rolling overcurrent window, hiccup cool-down, strike counter, soft-start ramp
// and the per-cycle PWM mask. Switching cycles are counted on Osc_sync, the raw
// modulator, never on the masked PWM_out. The hiccup timer and the PWM mask
// count clocks.
fault_arbiter u_fault_arbiter ( .clk(clk),
                                .rst_n(rst_n),
                                .trip_run(trip_run),
                                .trip_ss(trip_ss),
                                .fault_count_run_out(fault_count_run),
                                .fault_count_ss_out(fault_count_ss),
                                .pwm_sync(Osc_sync),
                                .cp_sync(CP_sync),
                                .ss_active(ss_active),
                                .run_active(run_active),
                                .window_trip(window_trip),
                                .window_trip_SS(window_trip_SS)
                                );
hiccup_timer u_hiccup_timer ( .clk(clk),
                                .rst_n(rst_n),
                                .base_clks(hiccup_base),
                                .hiccup_active(hiccup_active),
                                .strike_level(strike_level),
                                .hiccup_done(hiccup_done)
                                );

strike_counter u_strike_counter ( .clk(clk),
                                .rst_n(rst_n),
                                .max_strikes(max_strikes),
                                .clean_run_target(clean_run_target),
                                .pwm_sync(Osc_sync),
                                .hiccup_active(hiccup_active),
                                .run_active(run_active),
                                .window_trip(window_trip),
                                .strike_level(strike_level),
                                .latch_assert(latch_out)
                                );
soft_start u_soft_start ( .clk(clk),
                                .rst_n(rst_n),
                                .pwm_sync(Osc_sync),
                                .ss_active(ss_active),
                                .run_active(run_active),
                                .max_on_counts(max_on_counts),
                                .max_on_limit(max_on_limit),
                                .cycles_per_step(cycles_per_step),
                                .SS_done(SS_done)
                                );

pwm_mask u_pwm_mask ( .clk(clk),
                        .rst_n(rst_n),
                        .pwm_sync(Osc_sync),
                        .max_on_counts(max_on_counts),
                        .pwm_out(PWM_out)
                        );

// ============================================================
// Host interface, built only with TELEMETRY_EN
// ============================================================
/*
MISO is driven here and nowhere else. spi_slave's sdio_out carries the read
data and sdio_oe is high exactly while spi_slave is in S_READ, so MISO shows read
data during the read data phase and is held low at every other time - a plain
output, with no tri-state anywhere in the design. Both terms are flops that
change on different SCK edges while bits are sent, so MISO does not glitch. The
spi_slave port names keep the sdio_ prefix of the original 3-wire bus.
*/
if (TELEMETRY_EN) begin : g_telemetry

    assign MISO = sdio_oe & sdio_out;

    spi_slave u_spi_slave ( .clk(clk),
                            .rst_n(rst_n),
                            .sck(sck_filt),
                            .cs_n(cs_n_filt),
                            .sdio_in(mosi_filt),
                            .sdio_out(sdio_out),
                            .sdio_oe(sdio_oe),
                            .addr(spi_addr),
                            .wr_en(spi_wr_en),
                            .wdata(spi_wdata),
                            .rdata(spi_rdata),
                            .rd_first(spi_rd_first),
                            .rd_byte_done(spi_rd_byte_done),
                            .integrity_ok(spi_integrity_ok),
                            .txn_abort(spi_abort)
                            );

    reg_file u_reg_file ( .clk(clk),
                          .rst_n(rst_n),

                          // host access port
                          .addr(spi_addr),
                          .wr_en(spi_wr_en),
                          .wdata(spi_wdata),
                          .rdata(spi_rdata),
                          .rd_first(spi_rd_first),
                          .rd_byte_done(spi_rd_byte_done),
                          .integrity_OK(spi_integrity_ok),
                          .txn_abort(spi_abort),

                          // status in - debounced copies, so telemetry matches what
                          // the supervisor is actually acting on. CP is the raw
                          // synchronised level: nothing debounces it.
                          .sup_state(sup_state),
                          .pgood(PGOOD),
                          .latch_state(latch_stat_sync_db),
                          .en_switch(en_from_switch_sync_db),
                          .en_switch_rise(en_switch_rise),
                          .cp_state(CP_sync),
                          .otp_state(OTP_sync_db),
                          .uvlo_state(UVLO_sync_db),
                          .strike_level(strike_level),
                          .duty_count(duty_count),          
                          .prev_period(prev_period),         
                          .fault_count_run(fault_count_run),
                          .fault_count_ss(fault_count_ss),
                          .fault_reg(fault_reg),
                          .timestamp_ms(timestamp_ms),
                          .fault_time(fault_time),
                          .fault_reg_read_done(fault_reg_read_done),
                      
                          // control out
                          .spi_enable(spi_enable),
                          .trip_run(trip_run),
                          .trip_ss(trip_ss),
                          .max_strikes(max_strikes),
                          .max_on_limit(max_on_limit),
                          .hiccup_base(hiccup_base),
                          .cycles_per_step(cycles_per_step),
                          .clean_run_target(clean_run_target)
                          );

    /*
    Telemetry only. pwm_stats drives no control path and takes no part in any
    protection timing, so it runs unconditionally from the synchronised PWM rather
    than being gated on any supervisor state - duty and period are as interesting
    during a fault as during normal running.
    */
    pwm_stats u_pwm_stats ( .clk(clk),
                            .rst_n(rst_n),
                            .pwm_sync(Osc_sync),
                            .duty_count(duty_count),
                            .prev_period(prev_period)
                            );

    /*
    The fault log. It captures only in S_SS and S_RUN, and latch_out rises in
    S_HICCUP, so in this design the log's LATCH bit is never set. A strike latch
    shows as the STATUS latch bit and a solid Red_LED1 instead.
    */
     fault_cause u_fault_cause (
                                .clk(clk),
                                .rst_n(rst_n),
                                .otp_state(OTP_sync_db),
                                .uvlo_state(UVLO_sync_db),
                                .latch_state(latch_stat_sync_db),
                                .latch_assert(latch_out),
                                .window_trip(window_trip),
                                .window_trip_SS(window_trip_SS),
                                .ss_active(ss_active),
                                .run_active(run_active),
                                .fault_reg_read_done(fault_reg_read_done),
                                .timestamp_ms(timestamp_ms),
                                .fault_time(fault_time),
                                .fault_reg(fault_reg)
                            );

end
else begin : g_no_telemetry

    /*
    No host interface. MISO is held low, the SPI inputs are unused, and every
    value reg_file would have held is tied to the package constant reg_file
    resets to. spi_enable is tied high so the enable switch alone gates the
    converter - the same as an enabled build whose host has never written
    CONTROL.
    */
    assign MISO             = 1'b0;
    assign spi_enable       = 1'b1;
    assign trip_run         = TRIP_W'(TRIP_RUN_DEFAULT);
    assign trip_ss          = TRIP_W'(TRIP_SS_DEFAULT);
    assign max_strikes      = STRIKE_W'(MAX_STRIKES_DEFAULT);
    assign max_on_limit     = ON_TIME_W'(MAX_ON_COUNTS_DEFAULT);
    assign hiccup_base      = HICCUP_BASE_W'(HICCUP_BASE_DEFAULT_CLKS);
    assign cycles_per_step  = CYC_STEP_W'(CYCLES_PER_STEP_DEFAULT);
    assign clean_run_target = CLEAN_RUN_W'(CLEAN_RUN_CYCLES);

end

// ============================================================
// Status
// ============================================================

// Power good. PGOOD_comp is synchronised but not debounced, so that the drop is
// immediate.
pgood_gen u_pgood_gen ( .clk(clk),
                        .rst_n(rst_n),
                        .pwm_sync(Osc_sync),
                        .pgood_comp(PGOOD_comp_sync),
                        .run_active(run_active),
                        .PGOOD(PGOOD)
                        );

// Time base for the fault log and the host's 5 s watchdog, so it goes with
// telemetry.
if (TELEMETRY_EN) begin : g_timestamp

    timestamp u_timestamp       (
                                    .clk(clk),
                                    .rst_n(rst_n),
                                    .timestamp_ms(timestamp_ms)
                                );

end

// Front-panel indicators. They show what is wrong now; the fault log keeps what
// went wrong. Built in both configurations.
fault_LED u_fault_LED       (   .clk(clk),
                                .rst_n(rst_n),
                                .otp_state(OTP_sync_db),
                                .uvlo_state(UVLO_sync_db),
                                .latch_state(latch_stat_sync_db),
                                .latch_assert(latch_out),
                                .strike_level(strike_level),
                                .ss_active(ss_active),
                                .run_active(run_active),
                                .pgood(PGOOD),
                                .Green_LED(Green_LED),
                                .pgood_LED(pgood_LED),
                                .Red_LED1(Red_LED1),
                                .Red_LED2(Red_LED2),
                                .Red_LED3(Red_LED3)
                            );

/*
switch_supply carries the same value as PGOOD but is a separate pin
because the two have different electrical jobs. PGOOD is telemetry,
driven into a high-impedance input. switch_supply sources base current
into the NPN that pulls the P-FET gate down, so it carries real
current and is the pin whose drive strength and series resistor
matter. Keeping them separate also keeps the changeover's switching
noise off the telemetry net.

The deassert is immediate, inherited from pgood_gen. No delay is added
here because the supervisor cannot observe how far the rail has
actually sagged - PGOOD_comp is a window comparator and reports only
in or out, so a droop and a collapse are indistinguishable. Handing
back at the first sign is the only assumption that is safe in both
cases, and it hands back while the buck output is still above the HV
LDO setpoint, so the node is carried by the body diode until the
Schottky picks up rather than waiting on the LDO loop.
*/
assign switch_supply = PGOOD;


/*
PWM_out is not gated by En in logic. En drives the LM5106 enable pin,
which holds both gate outputs low regardless of what the PWM input is
doing, so a second gate here would be a second shutdown path to keep
consistent. latch_out is driven straight from strike_counter's
latch_assert and is also read back by the supervisor.
*/


endmodule

`default_nettype wire

