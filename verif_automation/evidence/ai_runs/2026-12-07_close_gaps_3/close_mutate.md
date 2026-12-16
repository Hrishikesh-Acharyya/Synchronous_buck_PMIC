# Gap mutants against the new checkers (scratch) - reg_file - 2026-12-07_112906_close_gaps

Closed in scratch: 8; still alive: 2

| Mutant | Result | Detail |
|---|---|---|
| reg_file.947.AIM.338 | killed | assertion a_scratch_commits_latest, test scratch_control_sequencing |
| reg_file.948.AIM.285 | survived |  |
| reg_file.948.AIM.286 | killed | assertion a_unlock_key_falls_known_ways +1, test status_flags_in_long_writes +7 |
| reg_file.948.AIM.252 | killed | assertion a_scratch_keeps_control_pending, test status_flags_in_long_writes +5 |
| reg_file.951.AIM.107 | killed | assertion a_unlock_key_falls_known_ways +1, test key_and_control_flags_third_pass +4 |
| reg_file.951.AIM.110 | killed | assertion a_disable_key_rises_only_on_key, test disable_key_value_nibbles |
| reg_file.951.AIM.120 | killed | test disable_key_write_keeps_write_key_and_timer |
| reg_file.951.AIM.140 | killed | assertion a_disable_key_arms, test control_writes_through_model +7 |
| reg_file.951.AIM.17 | survived |  |
| reg_file.951.AIM.196 | killed | assertion a_disable_key_arms, test control_flags_in_long_writes +1 |
