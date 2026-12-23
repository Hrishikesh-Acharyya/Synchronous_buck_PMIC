# Trace quality for `spi_slave`

What the captured traces show of the module, and what they cannot speak about. A rule is mined only from what the traces reached: a signal that never toggled, an input never moved or a state never entered gives no rule, and a rule that held only because of that is a coincidence of the stimulus.

Sampled at every rising edge of `clk`; a clock counts when `rst_n` is not asserted and no signal of the module reads x or z.

| Trace | Kind | Seeds | Clocks per seed | Clocks | Counted | In reset | Resets after the first release | Parameters |
|---|---|---|---:|---:|---:|---:|---:|---|
| testbench | testbench | 1 | - | 1011399 | 1011189 | 210 | 40 | SCK_IDLE_TIMEOUT_CLKS=100 |
| shadow | shadow | 1-8 | 60000 | 480029 | 479957 | 72 | 23 | SCK_IDLE_TIMEOUT_CLKS=22 |
| shadow_r2 | shadow | 9-16 | 60000 | 480029 | 479933 | 96 | 31 | SCK_IDLE_TIMEOUT_CLKS=22 |
| testbench_s2 | testbench | 2 | - | 316699 | 316694 | 5 | 0 | SCK_IDLE_TIMEOUT_CLKS=100 |

The traces were built with different parameter values: a value tied to a parameter (a count's bound) differs between them, and is compared below as it was reached.

Total: 4 traces, 2288156 clocks, 2287773 counted, 94 resets after the first release (the shadow harness resets at every seed's start, and at random in mid-run); 3235 distinct features reached.

## Saturation

Stopped: the clock cap: 1276757 clocks captured, max_clocks 600000. 4 trace(s), 2288156 clocks, 3235 features, in 958.9 s. Stop rule: 2 round(s) in a row with no new feature; at most 8 shadow round(s) and 600000 clocks; each round's clocks per seed x2 the last, at most 32000.

| Round | Trace | Seeds | Clocks per seed | New features | Features | Examples of what was new |
|---:|---|---|---:|---:|---:|---|
| 0 | testbench | 1 | - | 2934 | 2934 | cross bit_count 0 byte_done 0; cross bit_count 0 cs_fall 0; cross bit_count 0 cs_fall 1; cross bit_count 0 cs_n 0 |
| 1 | shadow | 1-8 | 60000 | 264 | 3198 | cross bit_count 0 sck_timeout 1; cross bit_count 1 cs_fall 1; cross bit_count 1 cs_n 1; cross bit_count 1 cs_n_d 1 |
| 2 | shadow_r2 | 9-16 | 60000 | 7 | 3205 | cross byte_count 6 sck_timeout 1; cross byte_count 7 sck_timeout 1; event sck_timeout fall byte_count 6; event sck_timeout fall byte_count 7 |
| 2 | testbench_s2 | 2 | - | 30 | 3235 | cross byte_count 12 cs_fall 1; cross byte_count 12 cs_n 1; cross byte_count 12 cs_n_d 1; cross byte_count 12 cs_rise 1 |

## The cocotb suite's slice

The testbench traces come from the cocotb suite (`make -C sim tb_host_if`), not the whole of it: the whole suite runs millions of clocks more than a trace can be mined over. The first testbench trace ran 38 directed test(s) and random_walk with 30 events; each later round's testbench trace reran random_walk alone, 60 events, with a new seed. Checker set: all. Set by capture.py's --cocotb-tests, --cocotb-events, --cocotb-rerun-events and --cocotb-checkers (CAPTURE_OPTS= from make). What the other tests reach is not in these traces: a rule they would break can be listed here.

Directed tests run: `idle_bus_after_reset`, `read_identity_register`, `crc8_model_check`, `write_scratch_read_back`, `bad_crc_write_rejected`, `thresholds_reset_defaults`, `clamp_model_check`, `scratch_through_model`, `telemetry_through_model`, `timestamp_coherent_across_carry`, `fault_record_clear_pulse`, `bus_error_counter_saturates`, `miso_first_bit_and_wdata`, `crc_remainder_top_bit`, `wdata_holds_between_strobes`, `reset_restarts_idle_timeout`, `reset_with_sck_high`, `time_first_byte_live_counter`, `bus_err_high_byte`, `fault_clear_first_byte`, `time_2_first_byte_live_counter`, `fault_clear_alone_at_each_speed`, `time_before_first_snapshot_after_reset`, `reset_with_disable_key_armed`, `key_registers_read_in_short_key_frames`, `watchdog_expires_on_write_clock`, `watchdog_expires_with_enable_pending`, `watchdog_expires_with_disable_pending`, `watchdog_expires_on_abort_clock`, `watchdog_expires_on_enable_commit_clock`, `watchdog_expires_with_scratch_pending`, `watchdog_expires_on_disable_commit_clock`, `arm_timer_under_veto_and_other_writes`, `switch_press_beside_armed_keys`, `switch_press_beside_pending_control`, `switch_press_on_disable_commit_clock`, `write_key_register_refuses_disable_key`, `ftime0_first_bit_on_miso`.

## Signals

The traces' builds give `idle_counter` different widths: the Width column shows each build's width, and the bits below are those of the widest.

| Signal | Role | Width | Values seen | Min | Max | Changes | Changes per counted clock, per trace |
|---|---|---|---:|---:|---:|---:|---|
| `sck` | input | 1 | 2 | 0 | 1 | 295817 | testbench 0.03706, shadow 0.25871, shadow_r2 0.25827, testbench_s2 0.03226 |
| `cs_n` | input | 1 | 2 | 0 | 1 | 8325 | testbench 0.00115, shadow 0.00732, shadow_r2 0.00729, testbench_s2 0.00048 |
| `sdio_in` | input | 1 | 2 | 0 | 1 | 66529 | testbench 0.00198, shadow 0.06667, shadow_r2 0.0662, testbench_s2 0.00239 |
| `sdio_out` | output | 1 | 2 | 0 | 1 | 14227 | testbench 0.00237, shadow 0.01193, shadow_r2 0.0117, testbench_s2 0.00155 |
| `sdio_oe` | output | 1 | 2 | 0 | 1 | 3237 | testbench 0.00047, shadow 0.0028, shadow_r2 0.00276, testbench_s2 0.00029 |
| `addr` | output | 7 | 128 | 0 | 127 | 14184 | testbench 0.00199, shadow 0.01204, shadow_r2 0.01214, testbench_s2 0.00178 |
| `wr_en` | output | 1 | 2 | 0 | 1 | 10571 | testbench 0.0004, shadow 0.01016, shadow_r2 0.01049, testbench_s2 0.00081 |
| `wdata` | output | 8 | 256 | 0 | 255 | 5219 | testbench 0.00016, shadow 0.00505, shadow_r2 0.00522, testbench_s2 0.00039 |
| `rdata` | input | 8 | 256 | 0 | 255 | 48623 | testbench 0.00115, shadow 0.04959, shadow_r2 0.04862, testbench_s2 0.00103 |
| `rd_first` | output | 1 | 2 | 0 | 1 | 3268 | testbench 0.00047, shadow 0.00283, shadow_r2 0.00279, testbench_s2 0.00029 |
| `rd_byte_done` | output | 1 | 2 | 0 | 1 | 10128 | testbench 0.00297, shadow 0.00676, shadow_r2 0.00659, testbench_s2 0.00226 |
| `integrity_ok` | output | 1 | 2 | 0 | 1 | 2932 | testbench 0.00014, shadow 0.00281, shadow_r2 0.00291, testbench_s2 0.00015 |
| `txn_abort` | output | 1 | 2 | 0 | 1 | 2064 | testbench 0.00054, shadow 0.00162, shadow_r2 0.00153, testbench_s2 4e-05 |
| `sck_d` | internal | 1 | 2 | 0 | 1 | 295824 | testbench 0.03706, shadow 0.25873, shadow_r2 0.25827, testbench_s2 0.03226 |
| `cs_n_d` | internal | 1 | 2 | 0 | 1 | 8362 | testbench 0.00115, shadow 0.00735, shadow_r2 0.00734, testbench_s2 0.00048 |
| `sck_rise` | internal | 1 | 2 | 0 | 1 | 295839 | testbench 0.03706, shadow 0.25873, shadow_r2 0.2583, testbench_s2 0.03226 |
| `sck_fall` | internal | 1 | 2 | 0 | 1 | 295802 | testbench 0.03706, shadow 0.25871, shadow_r2 0.25825, testbench_s2 0.03226 |
| `cs_fall` | internal | 1 | 2 | 0 | 1 | 8380 | testbench 0.00115, shadow 0.00737, shadow_r2 0.00735, testbench_s2 0.00048 |
| `cs_rise` | internal | 1 | 2 | 0 | 1 | 8307 | testbench 0.00115, shadow 0.0073, shadow_r2 0.00728, testbench_s2 0.00048 |
| `bit_count` | internal | 3 | 8 | 0 | 7 | 148217 | testbench 0.01853, shadow 0.12968, shadow_r2 0.12944, testbench_s2 0.01614 |
| `byte_count` | internal | 4 | 16 | 0 | 15 | 21899 | testbench 0.00239, shadow 0.01959, shadow_r2 0.01958, testbench_s2 0.00216 |
| `byte_done` | internal | 1 | 2 | 0 | 1 | 36634 | testbench 0.00463, shadow 0.03197, shadow_r2 0.03195, testbench_s2 0.00402 |
| `rx_byte` | internal | 8 | 256 | 0 | 255 | 187100 | testbench 0.00717, shadow 0.185, shadow_r2 0.18408, testbench_s2 0.00854 |
| `spi_state` | internal | 3 | 6 | 0 | 5 | 13990 | testbench 0.0017, shadow 0.01253, shadow_r2 0.01247, testbench_s2 0.00087 |
| `spi_state_next` | internal | 3 | 6 | 0 | 5 | 13954 | testbench 0.0017, shadow 0.01249, shadow_r2 0.01243, testbench_s2 0.00087 |
| `rw` | internal | 1 | 2 | 0 | 1 | 3289 | testbench 0.00044, shadow 0.00289, shadow_r2 0.00285, testbench_s2 0.00029 |
| `sck_timeout` | internal | 1 | 2 | 0 | 1 | 272 | testbench 0.0, shadow 0.00031, shadow_r2 0.00025, testbench_s2 0.0 |
| `rx_shift` | internal | 7 | 128 | 0 | 127 | 130272 | testbench 0.0052, shadow 0.12846, shadow_r2 0.12797, testbench_s2 0.00615 |
| `crc` | internal | 8 | 256 | 0 | 255 | 142958 | testbench 0.01822, shadow 0.12458, shadow_r2 0.12438, testbench_s2 0.01595 |
| `held_data` | internal | 8 | 256 | 0 | 255 | 7360 | testbench 0.00024, shadow 0.00716, shadow_r2 0.00734, testbench_s2 0.00049 |
| `held_valid` | internal | 1 | 2 | 0 | 1 | 4261 | testbench 0.00015, shadow 0.00419, shadow_r2 0.00425, testbench_s2 0.00018 |
| `tx_shift` | internal | 8 | 256 | 0 | 255 | 31282 | testbench 0.00509, shadow 0.02643, shadow_r2 0.02569, testbench_s2 0.00354 |
| `idle_counter` | internal | 5, 7 | 101 | 0 | 100 | 2152368 | testbench 0.9767, shadow 0.88542, shadow_r2 0.88689, testbench_s2 0.99191 |

## State registers and small registers

### `bit_count` - a small register (a state or a count)

Reached (clocks in each): 0 398767, 1 272980, 2 269906, 3 269517, 4 269194, 5 268694, 6 268473, 7 270242.
Steps seen: 0->1 (18677), 1->0 (117), 1->2 (18551), 2->0 (15), 2->3 (18527), 3->0 (23), 3->4 (18495), 4->0 (19), 4->5 (18468), 5->0 (16), 5->6 (18445), 6->0 (14), 6->7 (18427), 7->0 (18423).
Reached in the testbench traces: 0, 1, 2, 3, 4, 5, 6, 7.
Reached in the shadow traces: 0, 1, 2, 3, 4, 5, 6, 7.

### `byte_count` - a small register (a state or a count)

Reached (clocks in each): 0 375153, 1 372107, 2 351428, 3 255768, 4 191122, 5 144256, 6 108108, 7 72439, 8 55314, 9 53857, 10 52488, 11 50924, 12 50299, 13 34102, 14 24603, 15 95805.
Steps seen: 0->1 (3896), 1->0 (60), 1->2 (3826), 2->0 (577), 2->3 (3238), 3->0 (733), 3->4 (2494), 4->0 (646), 4->5 (1832), 5->0 (577), 5->6 (1250), 6->0 (594), 6->7 (654), 7->0 (516), 7->8 (138), 8->0 (5), 8->9 (133), 9->0 (3), 9->10 (130), 10->0 (3), 10->11 (127), 11->0 (4), 11->12 (123), 12->0 (1), 12->13 (122), 13->0 (27), 13->14 (65), 14->0 (5), 14->15 (60), 15->0 (60).
Reached in the testbench traces: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15.
Reached in the shadow traces: 0, 1, 2, 3, 4, 5, 6, 7.

### `spi_state` - declared with the enum type `spi_states_t`

Reached (clocks in each): S_IDLE 99372, S_CMD 365980, S_WRITE 655081, S_TURN 194986, S_READ 953728, S_DEAD 18626.
Steps seen: S_IDLE->S_CMD (4209), S_CMD->S_IDLE (301), S_CMD->S_WRITE (2198), S_CMD->S_TURN (1671), S_CMD->S_DEAD (27), S_WRITE->S_IDLE (2105), S_WRITE->S_DEAD (65), S_TURN->S_IDLE (26), S_TURN->S_READ (1624), S_TURN->S_DEAD (16), S_READ->S_IDLE (1586), S_READ->S_DEAD (27), S_DEAD->S_IDLE (135).
Reached in the testbench traces: S_IDLE, S_CMD, S_WRITE, S_TURN, S_READ, S_DEAD.
Reached in the shadow traces: S_IDLE, S_CMD, S_WRITE, S_TURN, S_READ, S_DEAD.

### `spi_state_next` - declared with the enum type `spi_states_t`

Reached (clocks in each): S_IDLE 99317, S_CMD 365992, S_WRITE 655108, S_TURN 194990, S_READ 953740, S_DEAD 18626.
Steps seen: S_IDLE->S_CMD (4171), S_CMD->S_IDLE (301), S_CMD->S_WRITE (2198), S_CMD->S_TURN (1671), S_CMD->S_DEAD (27), S_WRITE->S_IDLE (2106), S_WRITE->S_DEAD (65), S_TURN->S_IDLE (26), S_TURN->S_READ (1625), S_TURN->S_DEAD (16), S_READ->S_IDLE (1586), S_READ->S_DEAD (27), S_DEAD->S_IDLE (135).
Reached in the testbench traces: S_IDLE, S_CMD, S_WRITE, S_TURN, S_READ, S_DEAD.
Reached in the shadow traces: S_IDLE, S_CMD, S_WRITE, S_TURN, S_READ, S_DEAD.

## Pulses no clock edge sampled

An input or the reset that moved and came back between two rising edges: every sample, and so every mined rule, misses it, and the design may still have acted on it (an asynchronous reset does). The miner marks an anomaly's break that follows one within its window.

| Trace | Signal | To | VCD time | Before clock |
|---|---|---:|---|---:|
| testbench | `rst_n` | 1 | 11753070024-11753080024 | 587665 |

## What the traces cannot speak about

- `sdio_in` never rose while `byte_count` was 14 (it did at other values): a rule that needs it to is untested there.
- `sdio_in` never fell while `byte_count` was 15 (it did at other values): a rule that needs it to is untested there.
- `cs_n` never rose while `spi_state` was S_IDLE (it did at other values): a rule that needs it to is untested there.
- `cs_n` never fell while `spi_state` was S_CMD, S_WRITE, S_TURN, S_READ, S_DEAD (it did at other values): a rule that needs it to is untested there.
- `sck` never rose while `spi_state_next` was S_IDLE (it did at other values): a rule that needs it to is untested there.
- `byte_count`: values the testbench reached and the shadow stimulus never did: 10, 11, 12, 13, 14, 15, 8, 9.
- Reached only by the testbench, in no trace of the other kind (27): max byte_count 15; max idle_counter 100; max idle_counter 75; step byte_count 10 0; step byte_count 10 11; step byte_count 11 0; step byte_count 11 12; step byte_count 12 0; step byte_count 12 13; step byte_count 13 0; step byte_count 13 14; step byte_count 14 0; ....
- Reached only by the shadow stimulus, in no trace of the other kind (10): step bit_count 2 0; step bit_count 4 0; step spi_state 1 5; step spi_state 3 0; step spi_state 3 5; step spi_state 4 5; step spi_state_next 1 5; step spi_state_next 3 0; step spi_state_next 3 5; step spi_state_next 4 5.
