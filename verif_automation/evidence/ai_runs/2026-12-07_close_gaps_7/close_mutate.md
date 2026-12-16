# Gap mutants against the new checkers (scratch) - reg_file - 2026-12-07_125749_close_gaps

Closed in scratch: 9; still alive: 1

| Mutant | Result | Detail |
|---|---|---|
| reg_file.968.SDL.1 | killed | assertion a_control_write_spends_disable_key +1, test control_writes_through_model +32 |
| reg_file.968.SIB.1 | killed | assertion a_control_write_spends_disable_key +3, test control_writes_through_model +32 |
| reg_file.968.CST.1 | killed | assertion a_control_write_spends_disable_key +2, test control_writes_through_model +32 |
| reg_file.971.AIM.164 | killed | assertion a_control_clear_bit_ignored_without_key, test key_and_control_flags_third_pass +2 |
| reg_file.971.AIM.287 | killed | assertion a_unlock_key_falls_known_ways +1, test key_and_control_flags_third_pass +5 |
| reg_file.985.AIM.160 | killed | assertion a_scratch_holds_without_write, test watchdog_through_model +2 |
| reg_file.985.AIM.178 | killed | assertion a_scratch_commits_latest, test key_and_control_flags_third_pass +4 |
| reg_file.985.AIM.201 | killed | assertion a_scratch_commits_latest, test key_and_control_flags_third_pass +3 |
| reg_file.990.AIM.303 | survived |  |
| reg_file.990.AIM.71 | killed | assertion a_no_state_survives_transaction, test keys_armed_then_aborted |
