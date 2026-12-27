# Suggested links (inferred - never counted)

For every PAC group none of whose labels traces to a requirement, the requirements of the same module whose quote shares the most words with the group's Purpose text (Jaccard >= 0.12, top 3). A suggestion is a lead for the designer, not a link: to make it one, add it to the requirement's links with how: explicit.

| Module | Group | Section | Line | Labels | Suggested |
|---|---|---|---:|---|---|
| fault_LED | Group 1 | handwritten | 84 | a_all_leds_dark_in_reset, c_all_leds_dark_in_reset | fault_LED.R007 (0.12) |
| fault_LED | Group 2 | handwritten | 113 | a_red2_follows_otp, a_red3_follows_uvlo, a_pgood_led_follows_pgood, c_red2_lit, c_red3_lit, c_pgood_led_lit | - |
| fault_LED | Group 3 | handwritten | 186 | a_green_shows_healthy_running, c_green_lit, c_green_dark_on_fault | - |
| fault_LED | Group 4 | handwritten | 230 | a_red1_solid_on_latch, c_red1_solid_on_latch | - |
| fault_LED | Group 5 | handwritten | 266 | a_red1_blinks_on_strikes, c_red1_blinks_on_strikes | fault_LED.R016 (0.17) |
| fault_LED | Group 6 | handwritten | 303 | a_red1_dark_when_clean, c_red1_dark_when_clean | - |
| fault_LED | Group 7 | handwritten | 333 | a_blink_counter_in_range, a_blink_counter_advances, a_blink_counter_wraps, c_blink_counter_at_max | - |
| fault_LED | Group 8 | handwritten | 401 | a_blink_toggles_on_wrap, a_blink_stable_otherwise, c_blink_high, c_blink_low | fault_LED.R012 (0.14) |
| fault_LED | Group 9 | gap_closure | 453 | a_blink_timebase_clear_in_reset, c_blink_timebase_clear_in_reset | fault_LED.D001 (0.18), fault_LED.R007 (0.16) |
| fault_arbiter | Group 1 | handwritten | 127 | a_active_signals_mutually_exclusive, a_trip_signals_within_bounds, c_run_active_and_not_ss_active, c_ss_active_and_no... | - |
| fault_arbiter | Group 2 | handwritten | 195 | a_reset_clears, c_reset_clears | - |
| fault_arbiter | Group 4 | handwritten | 287 | a_run_count_bounded, a_ss_count_bounded, c_run_count_full, c_ss_count_full | - |
| fault_arbiter | Group 7 | handwritten | 462 | a_inactive_clears, c_clear_run_nonzero, c_clear_ss_nonzero | - |
| fault_arbiter | Group 11 | trace_mined | 781 | a_reset_values_after_pulse, c_reset_values_after_pulse | - |
| fault_cause | Group 1 | handwritten | 109 | a_reset_clears, c_reset_clears | - |
| fault_cause | Group 2 | handwritten | 138 | a_read_clears, c_read_clears, c_read_beats_capture | - |
| fault_cause | Group 3 | handwritten | 181 | a_capture_while_running, c_capture_oc, c_capture_uvlo, c_capture_otp, c_capture_latch, c_capture_ovp | - |
| fault_cause | Group 4 | handwritten | 226 | a_hold_when_stopped, c_hold_when_stopped | fault_cause.R007 (0.17) |
| fault_cause | Group 5 | handwritten | 259 | a_time_at_episode_start, c_time_at_episode_start | fault_cause.R012 (0.17) |
| fault_cause | Group 6 | handwritten | 292 | a_time_moves_by_known_path, a_contract_states_exclusive, c_time_held_as_causes_add, c_ovp_vs_latch, c_merge_after_qui... | fault_cause.R012 (0.13) |
| fault_cause | Group 9 | trace_mined | 482 | a_reset_values_after_pulse, c_reset_values_after_pulse | - |
| hiccup_timer | Group 1 | handwritten | 135 | a_reset_done_low, c_reset_done_low | - |
| hiccup_timer | Group 2 | handwritten | 162 | a_done_cleared_outside, c_done_cleared_outside | - |
| hiccup_timer | Group 3 | handwritten | 193 | a_done_not_early, c_done_rises_level0, c_done_rises_level1, c_done_rises_level2, c_done_rises_level3 | - |
| hiccup_timer | Group 4 | handwritten | 238 | a_done_on_time, c_done_on_time | hiccup_timer.R004 (0.14) |
| hiccup_timer | Group 5 | handwritten | 271 | a_done_held, a_contract_base_legal, a_contract_strike_settles, a_contract_interval_fits, c_done_held, c_quick_reentry... | - |
| hiccup_timer | Group 6 | trace_mined | 428 | a_reset_values_after_pulse, c_reset_values_after_pulse | - |
| input_debounce | Group 1 | handwritten | 137 | a_flag_out_faithful, c_flag_out_faithful | input_debounce.R010 (0.12), input_debounce.R011 (0.12) |
| input_debounce | Group 2 | handwritten | 164 | a_flag_out_takes_RESET, c_flag_out_takes_RESET | input_debounce.R009 (0.43), input_debounce.R010 (0.14), input_debounce.R011 (0.14) |
| input_debounce | Group 3 | handwritten | 193 | a_flag_out_qualified, c_flag_out_qualified | input_debounce.D003 (0.14), input_debounce.D004 (0.14), input_debounce.D001 (0.13) |
| input_debounce | Group 4 | handwritten | 239 | a_ASSERT_and_RELEASE_work, c_ASSERT_works, c_RELEASE_works | - |
| input_debounce | Group 5 | handwritten | 282 | a_window_abandoned, c_window_abandoned | input_debounce.D001 (0.13), input_debounce.D004 (0.13) |
| input_debounce | Gap group 1 | gap_closure | 329 | a_gap1_counter_clear_in_reset, c_gap1_counter_clear_in_reset | input_debounce.D001 (0.14), input_debounce.D003 (0.12), input_debounce.D004 (0.12) |
| input_debounce | Gap group 2 | gap_closure | 362 | a_gap2_flag_out_qualified_strict, c_gap2_flag_out_qualified_strict | input_debounce.D005 (0.17), input_debounce.D008 (0.16), input_debounce.D003 (0.15) |
| input_sync | Group 4 | trace_mined | 171 | a_reset_values_after_pulse, c_reset_values_after_pulse | - |
| pgood_gen | Group 1 | handwritten | 52 | a_rst_n_mean_pgood_low, c_rst_n_mean_pgood_low | - |
| pgood_gen | Group 6 | handwritten | 217 | a_qualify_counter_saturates, c_qualify_counter_saturates | - |
| pgood_gen | Group 9 | gap_closure | 373 | a_dip_on_cycle_boundary_restarts, c_dip_on_cycle_boundary | - |
| pwm_mask | Group 1 | handwritten | 47 | a_mask_doesnt_produce_pwm, c_mask_doesnt_produce_pwm | - |
| pwm_mask | Group 2 | handwritten | 76 | a_pwm_out_cannot_go_back_up_once_truncated, c_pwm_out_cannot_go_back_up_once_truncated | pwm_mask.D003 (0.2), pwm_mask.D004 (0.17), pwm_mask.D002 (0.16) |
| pwm_mask | Group 3 | handwritten | 111 | a_pwm_out_low_on_reset, c_pwm_out_low_on_reset | pwm_mask.R003 (0.12) |
| pwm_mask | Group 4 | handwritten | 137 | a_counter_0_in_low_phase, c_counter_0_in_low_phase | pwm_mask.R003 (0.25) |
| pwm_mask | Group 5 | handwritten | 165 | a_short_pulses_pass, c_short_pulses_pass | pwm_mask.D002 (0.13), pwm_mask.D003 (0.12), pwm_mask.D004 (0.12) |
| pwm_mask | Group 6 | handwritten | 208 | a_long_pulses_truncated, c_long_pulses_truncated | pwm_mask.D003 (0.17) |
| pwm_mask | Gap closure group 1 | gap_closure | 306 | a_gc1_reset_clears_counter, a_gc1_reset_rearms_pulse, c_gc1_reset_clears_counter, c_gc1_reset_mid_pulse, c_gc1_reset_... | pwm_mask.D001 (0.12) |
| pwm_mask | Gap closure group 2 | gap_closure | 358 | a_gc2_pulse_passes_to_ceiling, a_gc2_pulse_cut_after_ceiling, c_gc2_pulse_passes_to_ceiling, c_gc2_last_passed_clock,... | pwm_mask.D003 (0.24) |
| pwm_mask | Gap closure group 3 | gap_closure | 413 | a_gc3_lowered_ceiling_cuts, c_gc3_lowered_ceiling_cuts | pwm_mask.D003 (0.14) |
| pwm_mask | Gap closure group 4 | gap_closure | 447 | a_gc4_stuck_high_stays_cut, c_gc4_stuck_high_stays_cut | - |
| pwm_mask | Group 11 | trace_mined | 707 | a_short_pulses_pass_across_reset, c_short_pulses_pass_across_reset | pwm_mask.D003 (0.2), pwm_mask.D002 (0.14), pwm_mask.D004 (0.14) |
| pwm_mask | Group 12 | trace_mined | 749 | a_pwm_out_follows_envelope_across_reset, c_pwm_out_follows_envelope_across_reset | pwm_mask.D003 (0.23), pwm_mask.D004 (0.14) |
| pwm_mask | Group 13 | trace_mined | 786 | a_reset_values_after_pulse, c_reset_values_after_pulse | pwm_mask.D003 (0.16) |
| pwm_stats | Group 1 | handwritten | 88 | a_outputs_zero_in_reset, c_outputs_zero_in_reset | - |
| pwm_stats | Group 7 | gap_closure | 406 | a_rise_after_reset_release, c_rise_after_reset_release | - |
| pwm_stats | Group 10 | trace_mined | 648 | a_counter_clears_on_rise_across_reset, a_counter_advances_otherwise_across_reset, c_counter_clears_on_rise_across_res... | - |
| pwm_stats | Group 11 | trace_mined | 709 | a_prev_period_captures_on_rise_across_reset, a_prev_period_stable_otherwise_across_reset, c_prev_period_nonzero_acros... | - |
| pwm_stats | Group 12 | trace_mined | 759 | a_duty_count_captures_on_fall_across_reset, a_duty_count_stable_otherwise_across_reset, c_duty_count_nonzero_across_r... | - |
| pwm_stats | Group 13 | trace_mined | 811 | a_counter_never_wraps_across_reset, a_counter_holds_at_ceiling_across_reset, c_counter_saturated_across_reset | pwm_stats.R008 (0.13) |
| pwm_stats | Group 14 | trace_mined | 864 | a_reset_values_after_pulse, c_reset_values_after_pulse | - |
| reg_file | Group 1 | handwritten | 201 | a_reset_values, c_in_reset | reg_file.D001 (0.15), reg_file.D002 (0.12) |
| reg_file | Group 2 | handwritten | 244 | a_live_regs_move_only_on_commit, a_no_state_survives_transaction, c_commit, c_abort_with_pending, c_scratch_committed | - |
| reg_file | Group 3 | handwritten | 304 | a_thresholds_in_safe_range, a_max_strikes_ceiling, c_max_on_at_ceiling | - |
| reg_file | Group 4 | handwritten | 364 | a_no_key_no_change, a_off_only_registers, a_multibyte_whole_or_nothing, a_only_written_thresholds_change, a_rejected_... | reg_file.R043 (0.23), reg_file.R059 (0.22) |
| reg_file | Group 5 | handwritten | 532 | a_disable_key_rises_only_on_key, a_unlock_key_rises_only_on_key, a_disable_key_falls_known_ways, a_unlock_key_falls_k... | reg_file.R039 (0.17), reg_file.D001 (0.14) |
| reg_file | Group 6 | handwritten | 705 | a_watchdog_restores, a_wd_restored_rises_only_on_expiry, a_wd_restored_falls_only_on_host_disable, a_veto_mark_moves_... | reg_file.D002 (0.15) |
| reg_file | Group 7 | handwritten | 788 | a_unmapped_reads_zero, a_identity_bytes, a_snapshot_moves_only_on_rd_first, a_snapshot_takes_live_time, a_fault_clear... | reg_file.R036 (0.14) |
| reg_file | Group 8 | handwritten | 884 | a_bus_err_moves_only_on_abort, a_bus_err_counts_one, a_bus_err_saturates, c_bus_err_counted, c_bus_err_saturated | reg_file.R050 (0.12) |
| reg_file | Group 1a | gap_closure | 986 | a_status_flag_bits, c_status_addr, c_status_unlock_only, c_status_disable_pending, c_status_enable_pending | reg_file.R010 (0.14), reg_file.R039 (0.12) |
| reg_file | Group 1b | gap_closure | 1032 | a_time0_first_byte_live, a_time1_first_byte_live, c_time0_first_stale, c_time1_first_stale | reg_file.R056 (0.17), reg_file.R017 (0.15), reg_file.R036 (0.13) |
| reg_file | Group 1c | gap_closure | 1087 | a_bus_err_bytes_read_back, c_bus_err_high_read | - |
| reg_file | Group 1d | gap_closure | 1117 | a_fault_clear_on_first_byte, c_fault_clear_first_byte | - |
| reg_file | Group 1e | gap_closure | 1153 | a_time2_first_byte_live, c_time2_first_stale | - |
| reg_file | Group 1f | gap_closure | 1187 | a_control_flag_bits, c_control_disable_only, c_control_pending_only | reg_file.R022 (0.18), reg_file.R039 (0.17), reg_file.D001 (0.16) |
| reg_file | Group 1g | gap_closure | 1226 | a_key_readbacks, c_key_disable_addr_unlock_armed, c_key_write_addr_unlock_armed | - |
| reg_file | Group 1h | gap_closure | 1264 | a_control_bits_by_source, c_control_unlock_only, c_control_scratch_only, c_control_disable_pending_hi, c_control_enab... | reg_file.R039 (0.15), reg_file.D001 (0.14), reg_file.R041 (0.13) |
| reg_file | Group 2a | gap_closure | 1314 | a_snapshot_reset, c_reset_with_stale_snapshot, c_reset_mid_transaction | - |
| reg_file | Group 2b | gap_closure | 1354 | a_watchdog_restores_on_write_clock, c_wd_expired_on_write_clock | - |
| reg_file | Group 2c | gap_closure | 1391 | c_wd_expired_enable_pending | - |
| reg_file | Group 2d | gap_closure | 1410 | a_veto_write_remarks, c_veto_write_stale_mark, c_veto_write_after_rejected, c_veto_write_rejecting | - |
| reg_file | Group 2e | gap_closure | 1455 | c_veto_abort_stale_mark | - |
| reg_file | Group 2f | gap_closure | 1474 | a_watchdog_restores_key_armed, c_wd_expired_disable_key_armed, c_wd_expired_write_key_armed | - |
| reg_file | Group 2g | gap_closure | 1513 | a_watchdog_restores_on_abort_clock, c_wd_expired_on_abort_clock | - |
| reg_file | Group 2h | gap_closure | 1546 | a_watchdog_restores_on_enable_commit, c_wd_expired_on_enable_commit | reg_file.D002 (0.15) |
| reg_file | Group 2i | gap_closure | 1583 | c_wd_expired_disable_pending | reg_file.D003 (0.13) |
| reg_file | Group 2j | gap_closure | 1604 | a_wd_release_keeps_pending_state, c_wd_release_en_pending, c_wd_release_scratch_pending, c_wd_release_disable_armed, ... | reg_file.D001 (0.14) |
| reg_file | Group 2k | gap_closure | 1660 | a_wd_release_keeps_arm_timer, c_wd_release_timer_running | - |
| reg_file | Group 2l | gap_closure | 1703 | a_wd_restored_cleared_by_disable_on_expiry_clock, c_wd_expired_on_disable_commit | - |
| reg_file | Group 1i | gap_closure | 1755 | a_clean_run_clamped, c_clean_commit_accepted, c_clean_commit_below_min, c_clean_commit_low_mid, c_clean_commit_high_m... | reg_file.R043 (0.13) |
| reg_file | Group 2a | gap_closure | 1843 | a_dirty_is_what_was_written, c_staged_trip_ss_alone, c_staged_max_on_alone, c_staged_hiccup_1_alone, c_staged_cyc_ste... | - |
| reg_file | Group 1j | gap_closure | 1892 | c_keyless_trip_run_alone, c_keyless_max_strikes_alone, c_keyless_hiccup_alone, c_keyless_clean_alone, c_keyless_write... | - |
| reg_file | Group 1k | gap_closure | 1948 | c_refused_from_clear_trip_ss, c_refused_from_clear_max_strikes, c_refused_from_clear_max_on, c_refused_from_clear_hic... | - |
| reg_file | Group 1m | gap_closure | 2006 | a_arm_timer_counts_while_armed, c_arm_counts_veto, c_arm_counts_disable_only, c_arm_counts_other_write | - |
| reg_file | Group 1n | gap_closure | 2050 | a_arm_timer_idle_without_key, c_arm_idle_en_pending | reg_file.R039 (0.14) |
| reg_file | Group 1o | gap_closure | 2085 | a_arm_lapse_takes_only_keys, c_arm_lapse_disable_armed, c_arm_lapse_en_pending, c_arm_lapse_scratch_pending | reg_file.D001 (0.16), reg_file.R039 (0.12) |
| reg_file | Group 1p | gap_closure | 2165 | a_disable_key_arms, c_disable_key_written, c_disable_key_under_veto, c_disable_key_with_en_pending | - |
| reg_file | Group 1q | gap_closure | 2210 | a_unlock_survives_other_writes, c_unlock_kept_disable_key_write, c_unlock_kept_scratch_write | - |
| reg_file | Group 1r | gap_closure | 2250 | a_scratch_keeps_control_pending, c_scratch_with_enable_pending, c_scratch_with_disable_pending | reg_file.D001 (0.18), reg_file.R039 (0.18) |
| reg_file | Group 1s | gap_closure | 2289 | a_scratch_commits_latest, c_scratch_rewritten | - |
| reg_file | Group 1t | gap_closure | 2326 | a_disable_key_write_keeps_control_pending, c_disable_key_write_with_control_pending | reg_file.D001 (0.15) |
| reg_file | Group 1u | gap_closure | 2361 | a_wrong_disable_key_disarms, c_wrong_disable_key_written | - |
| reg_file | Group 1v | gap_closure | 2396 | a_wrong_write_key_relocks, c_wrong_write_key_written, c_wrong_write_key_relock | reg_file.D004 (0.14), reg_file.R038 (0.14) |
| reg_file | Group 1w | gap_closure | 2433 | a_write_key_keeps_arm_timer, c_write_key_rewritten_late | - |
| reg_file | Group 1x | gap_closure | 2471 | a_disable_key_wins_at_saturation, c_disable_key_at_saturation | - |
| reg_file | Group 1y | gap_closure | 2504 | a_write_key_wins_at_saturation, c_write_key_at_saturation | reg_file.R023 (0.2) |
| reg_file | Group 1aa | gap_closure | 2537 | a_control_enable_write_pends, c_enable_write_enabled, c_enable_write_veto, c_enable_write_over_disable, c_enable_writ... | reg_file.D001 (0.16), reg_file.D003 (0.15), reg_file.R039 (0.15) |
| reg_file | Group 1ab | gap_closure | 2584 | a_control_disable_write_keyed, a_control_clear_bit_ignored_without_key, c_disable_write_keyed_nonzero, c_disable_writ... | reg_file.R039 (0.24), reg_file.D001 (0.15) |
| reg_file | Group 1ac | gap_closure | 2649 | a_control_write_spends_disable_key, a_control_write_keeps_write_key, c_enable_write_spends_key, c_enable_write_with_w... | reg_file.R039 (0.17), reg_file.R046 (0.13) |
| reg_file | Group 1ad | gap_closure | 2707 | a_write_key_arms, c_write_key_with_en_pending, c_write_key_with_disable_pending, c_write_key_with_scratch_pending | reg_file.D007 (0.12), reg_file.D008 (0.12) |
| reg_file | Group 1ae | gap_closure | 2749 | a_scratch_survives_key_and_control_writes, c_scratch_kept_control, c_scratch_kept_write_key, c_scratch_kept_disable_key | reg_file.D004 (0.14), reg_file.D005 (0.13), reg_file.D006 (0.13) |
| reg_file | Group 1af | gap_closure | 2792 | a_honoured_disable_keeps_write_key_and_timer, c_honoured_disable_both_keys | reg_file.R039 (0.17), reg_file.D001 (0.13) |
| reg_file | Group 1ag | gap_closure | 2837 | a_disable_honoured_at_saturation, c_disable_honoured_at_saturation | reg_file.R039 (0.16) |
| reg_file | Group 1ah | gap_closure | 2876 | a_honoured_disable_replaces_enable, c_honoured_disable_over_enable, c_honoured_disable_under_veto, c_honoured_disable... | reg_file.R039 (0.13), reg_file.D001 (0.12) |
| reg_file | Group 1ai | gap_closure | 2937 | a_scratch_holds_without_write, c_commit_control_no_scratch, c_commit_threshold_no_scratch | - |
| reg_file | Group 2a | gap_closure | 2990 | a_switch_rise_keeps_keys, a_switch_beats_pending_control, a_switch_beats_disable_commit, c_switch_with_disable_key, c... | - |
| reg_file | Group 1g | gap_closure | 3074 | a_switch_beats_armed_disable_key, a_switch_keeps_pending_control, a_switch_keeps_pending_scratch, c_switch_veto_disab... | - |
| reg_file | Group 1aj | gap_closure | 3151 | c_keyed_commit_trip_run_unwritten, c_keyed_commit_trip_ss_no_trip_run, c_off_only_accepted_after_refusal, c_off_only_... | - |
| reg_file | Group 1ak | gap_closure | 3191 | a_commit_at_saturation_accepted, c_commit_at_saturation | - |
| reg_file | Group 1m | gap_closure | 3280 | a_trip_run_clamped_full_width, a_trip_ss_clamped_full_width, a_cyc_step_clamped_full_width, a_hiccup_clamped_full_wid... | reg_file.D005 (0.13) |
| reg_file | Group 1z | gap_closure | 3394 | a_rearm_at_saturation_fresh_timer, c_rearm_at_saturation_disable_key, c_rearm_at_saturation_write_key | - |
| soft_start | Group 1 | handwritten | 155 | a_reset_floor, c_reset_floor | - |
| soft_start | Group 2 | handwritten | 185 | a_floor_when_idle, c_floor_when_idle | soft_start.R003 (0.17), soft_start.R007 (0.14) |
| soft_start | Group 3 | handwritten | 217 | a_hold_in_run, c_hold_in_run | soft_start.R004 (0.21), soft_start.R007 (0.16), soft_start.R003 (0.15) |
| soft_start | Group 4 | handwritten | 248 | a_ceiling_within_limit, c_ceiling_within_limit, c_ceiling_clamped | soft_start.R008 (0.14), soft_start.R004 (0.13) |
| soft_start | Group 5 | handwritten | 289 | a_ceiling_moves_by_known_path, c_ceiling_steps, c_ceiling_to_floor, c_ceiling_clamp_lands | - |
| soft_start | Group 6 | handwritten | 340 | a_window_steps_ceiling, c_window_steps_ceiling | soft_start.R005 (0.15), soft_start.R008 (0.14) |
| soft_start | Group 7 | handwritten | 373 | a_done_rises_at_target, c_done_rises | soft_start.R007 (0.12), soft_start.R008 (0.12) |
| soft_start | Group 8 | handwritten | 404 | a_done_follows_target, c_done_follows_target, c_no_ramp_needed | soft_start.R008 (0.18) |
| soft_start | Group 9 | handwritten | 440 | a_done_with_last_step, c_done_with_last_step | - |
| soft_start | Group 10 | handwritten | 477 | a_done_falls_on_exit, a_contract_states_exclusive, a_contract_inputs_legal, a_contract_step_stable, c_done_falls_on_e... | soft_start.R007 (0.14) |
| soft_start | Group 11 | gap_closure | 703 | a_step_waits_whole_window, c_step_waits_whole_window, c_step_lowered_between_ramps | - |
| soft_start | Group 12 | trace_mined | 765 | a_reset_values_after_pulse, c_reset_values_after_pulse | - |
| soft_start | Group 13 | trace_mined | 813 | a_ceiling_widens_only_after_low, c_ceiling_widens_only_after_low | soft_start.R005 (0.12) |
| spi_slave | Group 1 | handwritten | 310 | a_outputs_idle_in_reset, c_in_reset | - |
| spi_slave | Group 2 | handwritten | 342 | a_cs_moves_with_sck_low, c_cs_fall, c_cs_rise | - |
| spi_slave | Group 3 | handwritten | 376 | a_state_legal, a_cmd_entered_only_on_cs_fall, a_cs_fall_enters_cmd, a_idle_entered_only_on_cs_rise, a_cs_rise_enters_... | spi_slave.R046 (0.16), spi_slave.R030 (0.14) |
| spi_slave | Group 4 | handwritten | 528 | a_dead_entered_at_boundary, a_silence_forces_dead, c_timeout_in_cmd, c_timeout_in_write, c_timeout_in_read | spi_slave.D001 (0.15) |
| spi_slave | Group 5 | handwritten | 585 | a_miso_enable_tracks_read, a_miso_changes_on_sck_fall, c_miso_driven, c_miso_bit_launched | spi_slave.R054 (0.17), spi_slave.D005 (0.12) |
| spi_slave | Group 6 | handwritten | 634 | a_addr_loads_from_command, a_addr_steps_after_strobe, a_addr_steps_after_read_byte, a_addr_holds_otherwise, c_addr_lo... | - |
| spi_slave | Group 7 | handwritten | 722 | a_strobe_one_clock, a_strobe_only_from_write, a_strobe_not_with_end_pulse, a_strobe_count_excludes_crc, c_strobe, c_s... | spi_slave.R032 (0.15), spi_slave.D008 (0.14), spi_slave.R025 (0.14) |
| spi_slave | Group 8 | handwritten | 805 | a_rd_first_on_last_turn_fall, a_rd_first_once, a_read_phase_after_rd_first, a_rd_byte_done_exact, c_rd_first, c_rd_by... | spi_slave.R062 (0.17), spi_slave.R061 (0.13), spi_slave.R027 (0.12) |
| spi_slave | Group 9 | handwritten | 887 | a_end_pulses_exclusive, a_end_pulses_follow_cs_rise, a_write_always_resolved, a_read_never_resolved, a_truncated_comm... | - |
| spi_slave | Group 10 | gap_closure | 1047 | a_miso_still_outside_read, c_miso_quiet_antecedent, c_miso_quiet_turn, c_miso_quiet_dead | spi_slave.R046 (0.16), spi_slave.R027 (0.14), spi_slave.R030 (0.12) |
| spi_slave | Group 11 | gap_closure | 1097 | a_input_regs_reset_values, c_reset_after_sck_high, c_reset_after_cs_low, c_reset_after_idle_count | - |
| strike_counter | Group 1 | handwritten | 172 | a_reset_clears, c_reset_clears | strike_counter.R007 (0.17) |
| strike_counter | Group 2 | handwritten | 204 | a_strike_per_entry, c_strike_per_entry, c_entry_beats_clear | strike_counter.D002 (0.14), strike_counter.D003 (0.13) |
| strike_counter | Group 3 | handwritten | 242 | a_level_moves_by_known_path, c_level_up, c_level_cleared | strike_counter.D002 (0.16), strike_counter.R004 (0.13) |
| strike_counter | Group 4 | handwritten | 299 | a_latch_earned, c_latch_at_max1, c_latch_at_max2, c_latch_at_max3 | strike_counter.R002 (0.15) |
| strike_counter | Group 5 | handwritten | 339 | a_last_strike_trips, c_last_strike_trips | strike_counter.R002 (0.12) |
| strike_counter | Group 6 | handwritten | 377 | a_latch_held, c_latch_held | strike_counter.R006 (0.15) |
| strike_counter | Group 7 | handwritten | 408 | a_clear_earned, c_clear_earned | strike_counter.D002 (0.15), strike_counter.R004 (0.14), strike_counter.D003 (0.13) |
| strike_counter | Group 8 | handwritten | 453 | a_clean_run_clears, a_contract_states_exclusive, a_contract_inputs_legal, a_contract_target_stable, c_clean_run_clear... | strike_counter.R003 (0.3), strike_counter.D004 (0.15) |
| strike_counter | Group 9 | gap_closure | 585 | a_entry_after_release, c_entry_after_release | - |
| strike_counter | Group 10 | gap_closure | 618 | a_latch_survives_clean_run, c_latch_survives_clean_run | strike_counter.D003 (0.12) |
| strike_counter | Group 11 | gap_closure | 648 | a_forgiven_despite_trip, c_forgiven_despite_trip | strike_counter.D003 (0.15) |
| strike_counter | Group 12 | gap_closure | 682 | a_reset_clears_internals, c_reset_clears_internals, c_reset_after_pwm_high | strike_counter.D003 (0.16), strike_counter.D001 (0.13), strike_counter.R004 (0.13) |
| strike_counter | Group 17 | trace_mined | 887 | a_clear_exactly_when_due, c_clear_exactly_when_due, c_due_with_run_fallen | strike_counter.D002 (0.16), strike_counter.D003 (0.12) |
| strike_counter | Group 18 | trace_mined | 941 | a_level_moves_by_rtl_path, c_level_up_rtl_path, c_level_cleared_rtl_path | strike_counter.D003 (0.16), strike_counter.R004 (0.15) |
| strike_counter | Group 19 | trace_mined | 991 | a_reset_values_after_pulse, c_reset_values_after_pulse | - |
| supervisor | Group 1 | handwritten | 112 | a_reset_means_off, c_reset_means_off | - |
| supervisor | Group 2 | handwritten | 141 | a_ss_active_decode, a_run_active_decode, a_hiccup_active_decode, c_state_off, c_state_ss, c_state_run, c_state_hiccup | supervisor.D001 (0.13) |
| supervisor | Group 3 | handwritten | 216 | a_en_only_in_ss_or_run, c_en_in_ss, c_en_in_run | supervisor.R006 (0.14), supervisor.R004 (0.12) |
| supervisor | Group 4 | handwritten | 249 | a_hard_fault_holds_en_low, c_fault_before_exit_ss, c_fault_before_exit_run | - |
| supervisor | Group 5 | handwritten | 286 | a_en_high_when_allowed, c_allowed_in_ss, c_allowed_in_run | - |
| supervisor | Group 6 | handwritten | 319 | a_hard_fault_to_off, c_fault_before_exit_hiccup, c_fault_beats_ss_done, c_fault_beats_trip_ss, c_fault_beats_trip_run... | supervisor.D001 (0.14) |
| supervisor | Group 7 | handwritten | 370 | a_off_holds_on_fault, a_off_to_ss, c_off_to_ss, c_off_to_ss_with_stale_ss_done | supervisor.R006 (0.18) |
| supervisor | Group 8 | handwritten | 427 | a_ss_to_hiccup, a_ss_to_run, a_ss_holds, c_ss_to_hiccup, c_ss_trip_beats_done, c_ss_to_run, c_ss_holds, c_ss_ignores_... | - |
| supervisor | Group 9 | handwritten | 512 | a_run_to_hiccup, a_run_holds, c_run_to_hiccup, c_run_holds, c_run_ignores_trip_ss | - |
| supervisor | Group 10 | handwritten | 576 | a_hiccup_to_ss, a_hiccup_holds, c_hiccup_to_ss, c_retry_with_stale_ss_done, c_hiccup_holds, c_hiccup_ignores_trips, c... | supervisor.R006 (0.25) |
| timestamp | Group 2 | handwritten | 83 | a_prescalar_in_range, c_prescalar_at_max | - |
