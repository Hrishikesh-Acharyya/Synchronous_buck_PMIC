# Trace quality for `reg_file`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 1011399 | 1011189 | 210 | 40 | PMIC_ID=181, VERSION_ID=1, DISABLE_KEY_ID=209, WRITE_ACCESS_KEY_ID=167, ARM_TIMEOUT_W=16, ADDR_PMIC_ID=0, ADDR_VERSION=1, ADDR_CAPABILITY=2, ADDR_SCRATCH=3, ADDR_STATUS=16, ADDR_FAULT_FLAGS=17, ADDR_STRIKE_LEVEL=18, ADDR_DUTY_COUNT=19, ADDR_PREV_PERIOD=20, ADDR_FCOUNT_RUN=21, ADDR_FCOUNT_SS=22, ADDR_TIME_0=24, ADDR_TIME_1=25, ADDR_TIME_2=26, ADDR_BUS_ERR_L=27, ADDR_BUS_ERR_H=28, ADDR_FAULT_CAUSE=29, ADDR_FTIME_0=30, ADDR_FTIME_1=31, ADDR_FTIME_2=32, ADDR_DISABLE_KEY=64, ADDR_CONTROL=65, ADDR_WRITE_KEY=79, ADDR_TRIP_RUN=80, ADDR_TRIP_SS=81, ADDR_MAX_STRIKES=82, ADDR_MAX_ON=83, ADDR_HICCUP_0=84, ADDR_HICCUP_1=85, ADDR_HICCUP_2=86, ADDR_CYC_PER_STEP=87, ADDR_CLEAN_RUN_0=88, ADDR_CLEAN_RUN_1=89, ADDR_CLEAN_RUN_2=90, CAPABILITY_VAL=61, WD_TIMEOUT_MS=5000 |
| shadow | shadow | 1-8 | 20000 | 160028 | 159879 | 149 | 49 | PMIC_ID=181, VERSION_ID=1, DISABLE_KEY_ID=209, WRITE_ACCESS_KEY_ID=167, ARM_TIMEOUT_W=8, ADDR_PMIC_ID=0, ADDR_VERSION=1, ADDR_CAPABILITY=2, ADDR_SCRATCH=3, ADDR_STATUS=16, ADDR_FAULT_FLAGS=17, ADDR_STRIKE_LEVEL=18, ADDR_DUTY_COUNT=19, ADDR_PREV_PERIOD=20, ADDR_FCOUNT_RUN=21, ADDR_FCOUNT_SS=22, ADDR_TIME_0=24, ADDR_TIME_1=25, ADDR_TIME_2=26, ADDR_BUS_ERR_L=27, ADDR_BUS_ERR_H=28, ADDR_FAULT_CAUSE=29, ADDR_FTIME_0=30, ADDR_FTIME_1=31, ADDR_FTIME_2=32, ADDR_DISABLE_KEY=64, ADDR_CONTROL=65, ADDR_WRITE_KEY=79, ADDR_TRIP_RUN=80, ADDR_TRIP_SS=81, ADDR_MAX_STRIKES=82, ADDR_MAX_ON=83, ADDR_HICCUP_0=84, ADDR_HICCUP_1=85, ADDR_HICCUP_2=86, ADDR_CYC_PER_STEP=87, ADDR_CLEAN_RUN_0=88, ADDR_CLEAN_RUN_1=89, ADDR_CLEAN_RUN_2=90, CAPABILITY_VAL=61, WD_TIMEOUT_MS=5000 |
| shadow_r2 | shadow | 9-16 | 32000 | 256034 | 255776 | 258 | 90 | PMIC_ID=181, VERSION_ID=1, DISABLE_KEY_ID=209, WRITE_ACCESS_KEY_ID=167, ARM_TIMEOUT_W=8, ADDR_PMIC_ID=0, ADDR_VERSION=1, ADDR_CAPABILITY=2, ADDR_SCRATCH=3, ADDR_STATUS=16, ADDR_FAULT_FLAGS=17, ADDR_STRIKE_LEVEL=18, ADDR_DUTY_COUNT=19, ADDR_PREV_PERIOD=20, ADDR_FCOUNT_RUN=21, ADDR_FCOUNT_SS=22, ADDR_TIME_0=24, ADDR_TIME_1=25, ADDR_TIME_2=26, ADDR_BUS_ERR_L=27, ADDR_BUS_ERR_H=28, ADDR_FAULT_CAUSE=29, ADDR_FTIME_0=30, ADDR_FTIME_1=31, ADDR_FTIME_2=32, ADDR_DISABLE_KEY=64, ADDR_CONTROL=65, ADDR_WRITE_KEY=79, ADDR_TRIP_RUN=80, ADDR_TRIP_SS=81, ADDR_MAX_STRIKES=82, ADDR_MAX_ON=83, ADDR_HICCUP_0=84, ADDR_HICCUP_1=85, ADDR_HICCUP_2=86, ADDR_CYC_PER_STEP=87, ADDR_CLEAN_RUN_0=88, ADDR_CLEAN_RUN_1=89, ADDR_CLEAN_RUN_2=90, CAPABILITY_VAL=61, WD_TIMEOUT_MS=5000 |
| testbench_s2 | testbench | 2 | - | 316699 | 316694 | 5 | 0 | PMIC_ID=181, VERSION_ID=1, DISABLE_KEY_ID=209, WRITE_ACCESS_KEY_ID=167, ARM_TIMEOUT_W=16, ADDR_PMIC_ID=0, ADDR_VERSION=1, ADDR_CAPABILITY=2, ADDR_SCRATCH=3, ADDR_STATUS=16, ADDR_FAULT_FLAGS=17, ADDR_STRIKE_LEVEL=18, ADDR_DUTY_COUNT=19, ADDR_PREV_PERIOD=20, ADDR_FCOUNT_RUN=21, ADDR_FCOUNT_SS=22, ADDR_TIME_0=24, ADDR_TIME_1=25, ADDR_TIME_2=26, ADDR_BUS_ERR_L=27, ADDR_BUS_ERR_H=28, ADDR_FAULT_CAUSE=29, ADDR_FTIME_0=30, ADDR_FTIME_1=31, ADDR_FTIME_2=32, ADDR_DISABLE_KEY=64, ADDR_CONTROL=65, ADDR_WRITE_KEY=79, ADDR_TRIP_RUN=80, ADDR_TRIP_SS=81, ADDR_MAX_STRIKES=82, ADDR_MAX_ON=83, ADDR_HICCUP_0=84, ADDR_HICCUP_1=85, ADDR_HICCUP_2=86, ADDR_CYC_PER_STEP=87, ADDR_CLEAN_RUN_0=88, ADDR_CLEAN_RUN_1=89, ADDR_CLEAN_RUN_2=90, CAPABILITY_VAL=61, WD_TIMEOUT_MS=5000 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 4 traces, 1744160 clocks, 1743538 counted, 179 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 2618 distinct features reached.

## Saturation

Stopped: the clock cap: 732761 clocks captured, max_clocks 600000. 4 trace(s), 1744160 clocks, 2618 features, in 845.8 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 1810 | 1810 | cross max_strikes 2 cp_state 0; cross max_strikes 2 disable_armed 0; cross max_strikes 2 en_pending 0; cross max_strikes 2 en_pending 1 |
| 1 | shadow | 1-8 | 20000 | 697 | 2507 | cross sup_state 0 cp_state 1; cross sup_state 0 en_switch 1; cross sup_state 0 pgood 1; cross sup_state 0 uvlo_state 1 |
| 2 | shadow_r2 | 9-16 | 32000 | 26 | 2533 | cross sup_state 2 spi_enable 0; cross sup_state 2 wd_expired 1; cross sup_state 3 spi_enable 0; event spi_enable fall sup_state 2 |
| 2 | testbench_s2 | 2 | - | 85 | 2618 | cross max_strikes 1 cp_state 0; cross max_strikes 1 disable_armed 0; cross max_strikes 1 en_pending 0; cross max_strikes 1 en_pending_val 0 |

## The cocotb suite's slice

The testbench traces come from the cocotb suite (`make -C sim tb_host_if`), not the whole of it: the whole suite runs millions of clocks more than a trace can be mined over. The first testbench trace ran 38 directed test(s) and random_walk with 30 events; each later round's testbench trace reran random_walk alone, 60 events, with a new seed. Checker set: all. Set by capture.py's --cocotb-tests, --cocotb-events, --cocotb-rerun-events and --cocotb-checkers (CAPTURE_OPTS= from make). What the other tests reach is not in these traces: a rule they would break can be listed here.

Directed tests run: `idle_bus_after_reset`, `read_identity_register`, `crc8_model_check`, `write_scratch_read_back`, `bad_crc_write_rejected`, `thresholds_reset_defaults`, `clamp_model_check`, `scratch_through_model`, `telemetry_through_model`, `timestamp_coherent_across_carry`, `fault_record_clear_pulse`, `bus_error_counter_saturates`, `miso_first_bit_and_wdata`, `crc_remainder_top_bit`, `wdata_holds_between_strobes`, `reset_restarts_idle_timeout`, `reset_with_sck_high`, `time_first_byte_live_counter`, `bus_err_high_byte`, `fault_clear_first_byte`, `time_2_first_byte_live_counter`, `fault_clear_alone_at_each_speed`, `time_before_first_snapshot_after_reset`, `reset_with_disable_key_armed`, `key_registers_read_in_short_key_frames`, `watchdog_expires_on_write_clock`, `watchdog_expires_with_enable_pending`, `watchdog_expires_with_disable_pending`, `watchdog_expires_on_abort_clock`, `watchdog_expires_on_enable_commit_clock`, `watchdog_expires_with_scratch_pending`, `watchdog_expires_on_disable_commit_clock`, `arm_timer_under_veto_and_other_writes`, `switch_press_beside_armed_keys`, `switch_press_beside_pending_control`, `switch_press_on_disable_commit_clock`, `write_key_register_refuses_disable_key`, `ftime0_first_bit_on_miso`.

## Signals

The traces' builds give `arm_timer` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `addr` | input | 7 | 128 | 0 | 127 | 22327 | testbench 0.00199, shadow 0.04807, shadow_r2 0.04716, testbench_s2 0.00178 |
| `wr_en` | input | 1 | 2 | 0 | 1 | 75110 | testbench 0.0004, shadow 0.17924, shadow_r2 0.17903, testbench_s2 0.00081 |
| `wdata` | input | 8 | 80 | 0 | 255 | 37281 | testbench 0.00016, shadow 0.08832, shadow_r2 0.08941, testbench_s2 0.00039 |
| `rdata` | output | 8 | 253 | 0 | 255 | 20746 | testbench 0.00115, shadow 0.04633, shadow_r2 0.04633, testbench_s2 0.00103 |
| `rd_first` | input | 1 | 2 | 0 | 1 | 8035 | testbench 0.00047, shadow 0.01772, shadow_r2 0.01811, testbench_s2 0.00029 |
| `rd_byte_done` | input | 1 | 2 | 0 | 1 | 11264 | testbench 0.00297, shadow 0.01816, shadow_r2 0.01814, testbench_s2 0.00226 |
| `integrity_OK` | input | 1 | 2 | 0 | 1 | 2560 | testbench 0.00014, shadow 0.00572, shadow_r2 0.00572, testbench_s2 0.00015 |
| `txn_abort` | input | 1 | 2 | 0 | 1 | 2106 | testbench 0.00054, shadow 0.0037, shadow_r2 0.00375, testbench_s2 4e-05 |
| `sup_state` | input | 2 | 4 | 0 | 3 | 1246 | testbench 0.0, shadow 0.00315, shadow_r2 0.00289, testbench_s2 1e-05 |
| `pgood` | input | 1 | 2 | 0 | 1 | 20874 | testbench 0.0, shadow 0.0498, shadow_r2 0.05048, testbench_s2 0.0 |
| `latch_state` | input | 1 | 2 | 0 | 1 | 20795 | testbench 0.0, shadow 0.04978, shadow_r2 0.05018, testbench_s2 0.0 |
| `en_switch` | input | 1 | 2 | 0 | 1 | 21032 | testbench 0.0, shadow 0.05048, shadow_r2 0.05067, testbench_s2 0.0 |
| `en_switch_rise` | input | 1 | 2 | 0 | 1 | 358 | testbench 1e-05, shadow 0.00081, shadow_r2 0.00084, testbench_s2 1e-05 |
| `cp_state` | input | 1 | 2 | 0 | 1 | 20770 | testbench 0.0, shadow 0.04919, shadow_r2 0.05045, testbench_s2 0.0 |
| `otp_state` | input | 1 | 2 | 0 | 1 | 20810 | testbench 0.0, shadow 0.04989, shadow_r2 0.05017, testbench_s2 0.0 |
| `uvlo_state` | input | 1 | 2 | 0 | 1 | 20786 | testbench 0.0, shadow 0.04995, shadow_r2 0.05004, testbench_s2 0.0 |
| `strike_level` | input | 2 | 4 | 0 | 3 | 31246 | testbench 0.0, shadow 0.07473, shadow_r2 0.07545, testbench_s2 0.0 |
| `duty_count` | input | 8 | 256 | 0 | 255 | 40798 | testbench 0.0, shadow 0.09833, shadow_r2 0.09804, testbench_s2 0.0 |
| `prev_period` | input | 8 | 256 | 0 | 255 | 40768 | testbench 0.0, shadow 0.098, shadow_r2 0.09813, testbench_s2 0.0 |
| `fault_count_run` | input | 5 | 32 | 0 | 31 | 39438 | testbench 0.0, shadow 0.09458, shadow_r2 0.09506, testbench_s2 0.0 |
| `fault_count_ss` | input | 6 | 64 | 0 | 63 | 40233 | testbench 0.0, shadow 0.09645, shadow_r2 0.097, testbench_s2 0.0 |
| `fault_reg` | input | 5 | 32 | 0 | 31 | 39471 | testbench 0.0, shadow 0.09525, shadow_r2 0.09478, testbench_s2 0.0 |
| `fault_time` | input | 24 | >=4096 | 0 | 16777215 | 40863 | testbench 0.0, shadow 0.09846, shadow_r2 0.09821, testbench_s2 0.0 |
| `timestamp_ms` | input | 24 | 2801 | 0 | 15275580 | 4163 | testbench 3e-05, shadow 0.01006, shadow_r2 0.00986, testbench_s2 1e-05 |
| `spi_enable` | output | 1 | 2 | 0 | 1 | 39 | testbench 3e-05, shadow 3e-05, shadow_r2 3e-05, testbench_s2 0.0 |
| `trip_run` | output | 6 | 6 | 1 | 16 | 19 | testbench 1e-05, shadow 4e-05, shadow_r2 1e-05, testbench_s2 1e-05 |
| `trip_ss` | output | 6 | 6 | 1 | 32 | 12 | testbench 0.0, shadow 3e-05, shadow_r2 1e-05, testbench_s2 1e-05 |
| `max_strikes` | output | 2 | 3 | 1 | 3 | 3 | testbench 0.0, shadow 0.0, shadow_r2 0.0, testbench_s2 1e-05 |
| `max_on_limit` | output | 7 | 6 | 12 | 83 | 8 | testbench 0.0, shadow 2e-05, shadow_r2 1e-05, testbench_s2 0.0 |
| `hiccup_base` | output | 20 | 1 | 250000 | 250000 | 0 | testbench 0.0, shadow 0.0, shadow_r2 0.0, testbench_s2 0.0 |
| `cycles_per_step` | output | 7 | 6 | 1 | 64 | 7 | testbench 0.0, shadow 1e-05, shadow_r2 2e-05, testbench_s2 0.0 |
| `clean_run_target` | output | 19 | 1 | 450000 | 450000 | 0 | testbench 0.0, shadow 0.0, shadow_r2 0.0, testbench_s2 0.0 |
| `fault_reg_read_done` | output | 1 | 2 | 0 | 1 | 208 | testbench 0.00011, shadow 0.00018, shadow_r2 0.0002, testbench_s2 4e-05 |
| `write_rejected` | internal | 1 | 2 | 0 | 1 | 194 | testbench 1e-05, shadow 0.00044, shadow_r2 0.00043, testbench_s2 2e-05 |
| `scratch_r` | internal | 8 | 37 | 0 | 255 | 207 | testbench 2e-05, shadow 0.00048, shadow_r2 0.00043, testbench_s2 1e-05 |
| `scratch_temp` | internal | 8 | 41 | 0 | 255 | 578 | testbench 2e-05, shadow 0.00151, shadow_r2 0.0012, testbench_s2 2e-05 |
| `scratch_pending` | internal | 1 | 2 | 0 | 1 | 712 | testbench 5e-05, shadow 0.00171, shadow_r2 0.00146, testbench_s2 4e-05 |
| `disable_armed` | internal | 1 | 2 | 0 | 1 | 690 | testbench 4e-05, shadow 0.0014, shadow_r2 0.00165, testbench_s2 0.0 |
| `unlock_armed` | internal | 1 | 2 | 0 | 1 | 1108 | testbench 2e-05, shadow 0.00266, shadow_r2 0.00251, testbench_s2 6e-05 |
| `arm_timer` | internal | 8, 16 | >=4096 | 0 | 4095 | 123280 | testbench 0.02631, shadow 0.12551, shadow_r2 0.12234, testbench_s2 0.14309 |
| `temp_trip_run` | internal | 8 | 31 | 0 | 255 | 906 | testbench 1e-05, shadow 0.00216, shadow_r2 0.00213, testbench_s2 2e-05 |
| `temp_trip_ss` | internal | 8 | 32 | 0 | 255 | 952 | testbench 0.0, shadow 0.00237, shadow_r2 0.0022, testbench_s2 2e-05 |
| `temp_max_strk` | internal | 8 | 28 | 0 | 255 | 872 | testbench 0.0, shadow 0.002, shadow_r2 0.00214, testbench_s2 1e-05 |
| `temp_max_on` | internal | 8 | 31 | 0 | 255 | 937 | testbench 0.0, shadow 0.00213, shadow_r2 0.0023, testbench_s2 1e-05 |
| `temp_hiccup_0` | internal | 8 | 29 | 0 | 255 | 292 | testbench 0.0, shadow 0.00067, shadow_r2 0.0007, testbench_s2 1e-05 |
| `temp_hiccup_1` | internal | 8 | 29 | 0 | 255 | 350 | testbench 0.0, shadow 0.00088, shadow_r2 0.0008, testbench_s2 1e-05 |
| `temp_hiccup_2` | internal | 8 | 27 | 0 | 255 | 391 | testbench 0.0, shadow 0.00085, shadow_r2 0.00097, testbench_s2 2e-05 |
| `temp_cyc_step` | internal | 8 | 28 | 0 | 255 | 891 | testbench 0.0, shadow 0.00189, shadow_r2 0.00228, testbench_s2 1e-05 |
| `temp_clean_0` | internal | 8 | 29 | 0 | 255 | 349 | testbench 0.0, shadow 0.00076, shadow_r2 0.00088, testbench_s2 1e-05 |
| `temp_clean_1` | internal | 8 | 27 | 0 | 255 | 333 | testbench 0.0, shadow 0.00084, shadow_r2 0.00077, testbench_s2 1e-05 |
| `temp_clean_2` | internal | 8 | 27 | 0 | 255 | 320 | testbench 0.0, shadow 0.00072, shadow_r2 0.00079, testbench_s2 1e-05 |
| `temp_dirty` | internal | 11 | 484 | 0 | 2047 | 5435 | testbench 6e-05, shadow 0.01254, shadow_r2 0.01281, testbench_s2 0.00029 |
| `en_pending` | internal | 1 | 2 | 0 | 1 | 2078 | testbench 5e-05, shadow 0.00474, shadow_r2 0.00495, testbench_s2 1e-05 |
| `en_pending_val` | internal | 1 | 2 | 0 | 1 | 2034 | testbench 2e-05, shadow 0.00472, shadow_r2 0.00493, testbench_s2 1e-05 |
| `bus_err_count` | internal | 16 | 263 | 0 | 65535 | 1052 | testbench 0.00027, shadow 0.00185, shadow_r2 0.00187, testbench_s2 2e-05 |
| `timestamp_snap` | internal | 24 | 1634 | 0 | 15275580 | 2356 | testbench 3e-05, shadow 0.00551, shadow_r2 0.00562, testbench_s2 1e-05 |
| `wd_mark` | internal | 24 | 2798 | 0 | 15275580 | 4302 | testbench 4e-05, shadow 0.01033, shadow_r2 0.0102, testbench_s2 1e-05 |
| `wd_expired` | internal | 1 | 2 | 0 | 1 | 22 | testbench 1e-05, shadow 3e-05, shadow_r2 2e-05, testbench_s2 0.0 |
| `wd_restored` | internal | 1 | 2 | 0 | 1 | 11 | testbench 1e-05, shadow 1e-05, shadow_r2 1e-05, testbench_s2 0.0 |
| `temp_hiccup_full` | internal | 24 | 554 | 0 | 16768423 | 1033 | testbench 0.0, shadow 0.0024, shadow_r2 0.00247, testbench_s2 4e-05 |
| `temp_clean_full` | internal | 24 | 538 | 0 | 16761767 | 1002 | testbench 0.0, shadow 0.00231, shadow_r2 0.00243, testbench_s2 2e-05 |
| `hiccup_all` | internal | 1 | 2 | 0 | 1 | 24 | testbench 0.0, shadow 4e-05, shadow_r2 1e-05, testbench_s2 4e-05 |
| `hiccup_any` | internal | 1 | 2 | 0 | 1 | 1096 | testbench 1e-05, shadow 0.00265, shadow_r2 0.00255, testbench_s2 4e-05 |
| `clean_all` | internal | 1 | 2 | 0 | 1 | 18 | testbench 0.0, shadow 3e-05, shadow_r2 2e-05, testbench_s2 3e-05 |
| `clean_any` | internal | 1 | 2 | 0 | 1 | 1046 | testbench 0.0, shadow 0.00244, shadow_r2 0.00251, testbench_s2 4e-05 |
| `off_ok` | internal | 1 | 2 | 0 | 1 | 609 | testbench 0.0, shadow 0.00161, shadow_r2 0.00136, testbench_s2 0.0 |
| `off_change` | internal | 1 | 2 | 0 | 1 | 2258 | testbench 1e-05, shadow 0.00532, shadow_r2 0.00541, testbench_s2 4e-05 |
| `threshold_reject` | internal | 1 | 2 | 0 | 1 | 772 | testbench 3e-05, shadow 0.00171, shadow_r2 0.00171, testbench_s2 0.0001 |

## State registers and small registers

### `sup_state` - declared with the enum type `state_t`

Reached (clocks in each): pmic_types_pkg::S_OFF 1095414, pmic_types_pkg::S_SS 96227, pmic_types_pkg::S_RUN 206027, pmic_types_pkg::S_HICCUP 345870.
Steps seen: pmic_types_pkg::S_OFF->pmic_types_pkg::S_SS (94), pmic_types_pkg::S_OFF->pmic_types_pkg::S_RUN (111), pmic_types_pkg::S_OFF->pmic_types_pkg::S_HICCUP (101), pmic_types_pkg::S_SS->pmic_types_pkg::S_OFF (82), pmic_types_pkg::S_SS->pmic_types_pkg::S_RUN (104), pmic_types_pkg::S_SS->pmic_types_pkg::S_HICCUP (110), pmic_types_pkg::S_RUN->pmic_types_pkg::S_OFF (96), pmic_types_pkg::S_RUN->pmic_types_pkg::S_SS (105), pmic_types_pkg::S_RUN->pmic_types_pkg::S_HICCUP (119), pmic_types_pkg::S_HICCUP->pmic_types_pkg::S_OFF (125), pmic_types_pkg::S_HICCUP->pmic_types_pkg::S_SS (92), pmic_types_pkg::S_HICCUP->pmic_types_pkg::S_RUN (107).
Reached in the testbench traces: pmic_types_pkg::S_OFF, pmic_types_pkg::S_RUN, pmic_types_pkg::S_HICCUP.
Reached in the shadow traces: pmic_types_pkg::S_OFF, pmic_types_pkg::S_SS, pmic_types_pkg::S_RUN, pmic_types_pkg::S_HICCUP.

### `max_strikes` - a small register (a state or a count)

Reached (clocks in each): 1 111033, 2 32563, 3 1599942.
Steps seen: 1->3 (1), 3->1 (1), 3->2 (1).
Reached in the testbench traces: 1, 2, 3.
Reached in the shadow traces: 3.

## Pulses no clock edge sampled

An input or the reset that moved and came back between two rising edges: every sample, and so every mined rule, misses it, and the design may still have acted on it (an asynchronous reset does). The miner marks an anomaly's break that follows one within its window.

| Trace | Signal | To | VCD time | Before clock |
|---|---|---:|---|---:|
| testbench | `rst_n` | 1 | 11753070024-11753080024 | 587665 |

## What the traces cannot speak about

- Never changed on a counted clock, in any trace: `hiccup_base`, `clean_run_target` - no rule about how they move can be mined.
- `trip_run`: bits that never rose [1, 5], never fell [0, 1, 5].
- `trip_ss`: bits that never rose [3, 4], never fell [1].
- `max_strikes`: bits that never rose [0], never fell -.
- `max_on_limit`: bits that never rose [0, 1, 4, 6], never fell [2, 3, 5].
- `cycles_per_step`: bits that never rose [3, 5], never fell [0, 1, 2, 3, 5, 6].
- `arm_timer`: bits that never rose [14, 15], never fell [14, 15].
- `bus_err_count`: bits that never rose [9, 10, 11, 12, 13, 14, 15], never fell [8, 9, 10, 11, 12, 13, 14, 15].
- `txn_abort` never rose while `max_strikes` was 2 (it did at other values): a rule that needs it to is untested there.
- `pgood` never rose while `max_strikes` was 1, 2 (it did at other values): a rule that needs it to is untested there.
- `latch_state` never rose while `max_strikes` was 1, 2 (it did at other values): a rule that needs it to is untested there.
- `en_switch` never rose while `max_strikes` was 1, 2 (it did at other values): a rule that needs it to is untested there.
- `en_switch_rise` never rose while `max_strikes` was 1, 2 (it did at other values): a rule that needs it to is untested there.
- `cp_state` never rose while `max_strikes` was 1, 2 (it did at other values): a rule that needs it to is untested there.
- `otp_state` never rose while `max_strikes` was 1, 2 (it did at other values): a rule that needs it to is untested there.
- `uvlo_state` never rose while `max_strikes` was 1, 2 (it did at other values): a rule that needs it to is untested there.
- Signals only the testbench moved - the shadow profile never reaches them: `max_strikes`.
- `max_strikes`: values the testbench reached and the shadow stimulus never did: 1, 2.
- Reached only by the testbench, in no trace of the other kind (24): max arm_timer 4450; max arm_timer 8900; max bus_err_count 65535; max scratch_r 211; max scratch_temp 248; max temp_cyc_step 25; max temp_dirty 2047; max temp_hiccup_0 145; max temp_hiccup_0 175; max temp_max_strk 163; max temp_trip_ss 112; max temp_trip_ss 31; ....
- Reached only by the shadow stimulus, in no trace of the other kind (35): max cycles_per_step 64; max duty_count 255; max fault_count_run 31; max fault_count_ss 63; max fault_reg 31; max prev_period 255; max scratch_r 254; max strike_level 3; max temp_clean_0 255; max temp_clean_1 255; max temp_clean_2 255; max temp_cyc_step 255; ....
