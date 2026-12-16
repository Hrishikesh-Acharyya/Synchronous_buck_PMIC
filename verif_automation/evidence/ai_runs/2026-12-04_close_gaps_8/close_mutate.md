# Gap mutants against the new checkers (scratch) - reg_file - 2026-12-04_075428_close_gaps

Closed in scratch: 5; still alive: 5

| Mutant | Result | Detail |
|---|---|---|
| reg_file.570.AIM.269 | survived |  |
| reg_file.571.CID.1 | survived |  |
| reg_file.571.SDL.1 | survived |  |
| reg_file.571.STK.1 | survived |  |
| reg_file.571.CCS.1 | survived |  |
| reg_file.1006.AIM.241 | killed | assertion a_wd_release_keeps_pending_state, test watchdog_expires_with_scratch_pending |
| reg_file.1006.AIM.247 | killed | assertion a_wd_release_keeps_arm_timer, test watchdog_expires_with_key_armed |
| reg_file.1006.AIM.263 | killed | assertion a_watchdog_restores +1, test watchdog_expires_with_enable_pending +2 |
| reg_file.1006.AIM.355 | killed | assertion a_watchdog_restores +1, test watchdog_expires_with_enable_pending +1 |
| reg_file.1012.AIM.123 | killed | assertion a_wd_restored_cleared_by_disable_on_expiry_clock, test watchdog_expires_on_disable_commit_clock |
