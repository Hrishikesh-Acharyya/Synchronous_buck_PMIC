/*

# Filename:         pwm_stats.sv

# File Description: Telemetry for the incoming PWM from the analog
#                   modulator. Measures the length of each switching period
#                   in clk counts and the length of the high phase within
#                   it, and exports both for the previous complete period.
#
#                   The period is measured rather than assumed because the
#                   analog oscillator drifts from its nominal 111.1 clk
#                   ticks with temperature and component tolerance. Duty
#                   referenced to the nominal period would carry that drift
#                   straight into the error, and since duty times a known
#                   Vin infers Vout, the drift would appear as an output
#                   voltage error with no ADC in the loop to catch it.
#
#                   Exports raw clock counts rather than a computed duty
#                   cycle. A variable-denominator divide costs a few
#                   hundred LEs and will not close timing at 50 MHz in one
#                   cycle, and the reading MCU divides for free. The raw
#                   period also doubles as switching-frequency telemetry,
#                   which a quotient would discard.
#
#                   Both outputs describe the previous complete period and
#                   are captured from the same counter run, so they are
#                   always consistent with each other. Data is therefore one
#                   switching cycle old: the period is only known once it
#                   has ended.
#                   Note: both values read one count below the true clock
#                   counts, because the counter enters each period at zero;
#                   the host can add one to each.
#                   Note: they are a matched pair only from a pwm_sync rise
#                   to the next fall. From a fall to the next rise duty_count
#                   already holds the period in progress while prev_period
#                   holds the one before; reg_file reads both live (DUTY_COUNT,
#                   PREV_PERIOD) with no snapshot, so a host read can pair
#                   values from different periods.
#
#                   The period counter saturates at all-ones rather than
#                   wrapping. A stalled pwm_sync would otherwise roll it over
#                   and the next captured period would read short, which the
#                   host would take as a higher switching frequency. All-ones
#                   is a value a correct period can never produce, so it reads
#                   as out-of-range instead.
#
#                   Telemetry only. Drives no control path and takes no part
#                   in any protection timing.

# Global variables: None

*/
`timescale 1ns/1ps
`default_nettype none

module pwm_stats #(

// CNT_W: Width of the counter used to count number of periods. 
//        Derives base value from the nominal duty count defined in pmic_packages + 1 bit extra
//        to account for oscillator drift

parameter int CNT_W = pmic_types_pkg::CNT_W

) (input  wire logic clk,
                  input  wire logic rst_n,
                  //synchronised raw PWM
                  input  wire logic pwm_sync,          
                  //duty_count: keeps track of number of clock ticks the PWM was high for
                  output logic [CNT_W-1:0] duty_count, 
                  //prev_period: Stores the previous period length for calculations
                  output logic [CNT_W-1:0] prev_period
                  );

//pwm_fall: Gives idea of when the PWM has fallen for duty cycle measurement
logic pwm_fall;
//pwm_rise: Marks the start of the next switching cycle.
logic pwm_rise;
//pwm_sync_d: Delayed copy of pwm_sync, used to generate pwm_fall and pwm_rise
logic pwm_sync_d;
//period_counter: keeps track of how many clock ticks one switching cycle took
logic [CNT_W-1:0] period_counter;


always_ff @(posedge clk or negedge rst_n) begin

  /*
    Purpose:
    ---
    Create a one-clock delayed copy of the synchronised PWM so that the 
    start of a switching cycle and the end of HS conduction can be detected combinationally below.
  */

  if(!rst_n) begin

    pwm_sync_d <= 0;

  end

  else begin

    pwm_sync_d <= pwm_sync;

  end

end

/*
    Purpose:
    ---
    The blocks assign values to pwm_fall and pwm_rise. Check variable declaration comment
    for more information on the variables.
*/
always_comb pwm_fall = pwm_sync_d & ~pwm_sync;
always_comb pwm_rise = ~pwm_sync_d & pwm_sync;

always_ff @ (posedge clk or negedge rst_n) begin

  /*
    Purpose:
    ---
    Runs the period_counter. 
    Clears and starts the counter on PWM rise, and before clearing the counter
    the old value is read into prev_counter so the data is not lost.
    On pwm_fall, it reads the current period count into duty counts to keep track 
    of the HS conduction time, which is exported for the consumer to divide

    
  */

  if(!rst_n) begin

    period_counter <= 0;
    duty_count     <= 0;
    prev_period    <= 0;

  end

  else if (pwm_rise) begin

    prev_period    <= period_counter;
    period_counter <= 0;

  end

  // Saturate rather than wrap. The counter is sized for a period within
  // oscillator tolerance, so all-ones is only reached when pwm_sync has
  // stalled high - a dead modulator, a latched comparator, a broken trace.
  // Wrapping would make the next captured period read as a small number and
  // the host would conclude the oscillator had doubled in frequency. All-ones
  // is an out-of-range marker it can recognise instead, which matters because
  // duty times a known Vin infers Vout with no ADC in the loop to contradict
  // a plausible wrong answer.
  else if (period_counter == '1) begin

    if (pwm_fall) duty_count <= period_counter;

  end

  else if (pwm_fall) begin

    duty_count     <= period_counter;
    period_counter <= period_counter + 1;

  end

  else begin

    period_counter <= period_counter + 1;

  end

end

endmodule

`default_nettype wire

