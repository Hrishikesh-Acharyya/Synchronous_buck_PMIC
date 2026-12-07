# Gap mutants against the new checkers (scratch) - reg_file - 2026-12-07_121352_close_gaps

Closed in scratch: 8; still alive: 2

| Mutant | Result | Detail |
|---|---|---|
| reg_file.952.AIM.294 | survived |  |
| reg_file.952.AIM.302 | killed | assertion a_write_key_arms, test reset_with_enable_pending_and_write_key +2 |
| reg_file.952.AIM.308 | killed | assertion a_scratch_survives_key_and_control_writes +1, test key_and_control_flags_third_pass +10 |
| reg_file.952.AIM.83 | survived |  |
| reg_file.954.AIM.309 | killed | assertion a_scratch_survives_key_and_control_writes +1, test key_and_control_flags_third_pass +18 |
| reg_file.956.AIM.202 | killed | assertion a_control_enable_write_pends, test control_writes_order_in_one_transaction |
| reg_file.956.AIM.82 | killed | assertion a_control_clear_bit_ignored_without_key +1, test random_walk +1 |
| reg_file.958.AIM.142 | killed | assertion a_control_enable_write_pends, test control_writes_through_model +11 |
| reg_file.960.AIM.184 | killed | assertion a_unlock_key_falls_known_ways +1, test disable_key_write_keeps_write_key_and_timer +1 |
| reg_file.960.SDL.1 | killed | assertion a_control_write_spends_disable_key, test control_writes_through_model +6 |
