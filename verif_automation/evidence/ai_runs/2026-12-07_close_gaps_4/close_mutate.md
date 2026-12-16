# Gap mutants against the new checkers (scratch) - reg_file - 2026-12-07_115049_close_gaps

Closed in scratch: 10; still alive: 0

| Mutant | Result | Detail |
|---|---|---|
| reg_file.951.AIM.238 | killed | assertion a_disable_key_write_keeps_control_pending, test control_flags_in_long_writes +2 |
| reg_file.951.AIM.258 | killed | assertion a_disable_key_rises_only_on_key +1, test disable_key_value_nibbles +1 |
| reg_file.951.AIM.278 | killed | assertion a_disable_key_wins_at_saturation, test disable_key_on_saturating_clock |
| reg_file.951.AIM.290 | killed | assertion a_disable_key_rises_only_on_key +1, test near_miss_disable_keys |
| reg_file.951.AIM.293 | killed | assertion a_disable_key_arms +1, test threshold_commit_with_disable_key_armed +4 |
| reg_file.952.AIM.111 | killed | assertion a_unlock_key_rises_only_on_key +1, test near_miss_write_keys +1 |
| reg_file.952.AIM.115 | killed | assertion a_write_key_keeps_arm_timer, test key_and_control_flags_third_pass +3 |
| reg_file.952.AIM.18 | killed | assertion a_wrong_write_key_relocks, test wrong_write_key_relocks |
| reg_file.952.AIM.288 | killed | assertion a_write_key_wins_at_saturation, test write_key_on_saturating_clock |
| reg_file.952.AIM.291 | killed | assertion a_unlock_key_rises_only_on_key +1, test near_miss_write_keys |
