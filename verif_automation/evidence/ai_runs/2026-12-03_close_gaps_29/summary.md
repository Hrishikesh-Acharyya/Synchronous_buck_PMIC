# Gap closure for `reg_file` - 2026-12-03 - commit 7c661ed

Scratch run: `2026-12-03_224340_close_gaps`. Models: claude-sonnet-5-5. Gate: **FAILED**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | reg_file.260.AIM.316, reg_file.570.AIM.269, reg_file.570.SDL.1, reg_file.570.STK.1, reg_file.570.CCS.1, reg_file.570.SIB.1, reg_file.571.AIM.311, reg_file.571.CID.1, reg_file.571.SDL.1, reg_file.571.STK.1 | checker_and_stimulus | a_key_readbacks, c_key_disable_addr_unlock_armed, c_key_write_addr_unlock_armed, a_fault_clear_exact, a_fault_clear_on_first_byte, c_fault_clear_first_byte |

- group 1: I wrote no new files. The ref/ copies already hold the closure for every mutant in this group, so I did not pad them with new text. Key registers 0x40 and 0x4F: a_key_readbacks compares rdata with {7'b0, disable_armed} and {7'b0, unlock_armed} on every clock. It would fail on 570.SDL, STK, CCS, SIB and 571.SDL, STK, CID, and on 571.AIM.311 (readback follows the write-key flag). The stimulus is key_and_control_flags_third_pass. It writes 129 bytes from 0x4F with the write key armed, so the address passes 0x40 and returns to 0x4F with unlock_armed high and disable_armed low. That is about 1.05 ms of bus time, under the 1.31 ms arm lapse. One-byte read of 0x20 (260.AIM.316): a_fault_clear_exact requires fault_reg_read_done == (rd_byte_done && addr == 0x20) on every clock. a_fault_clear_on_first_byte names the first-byte case. The stimulus is fault_clear_first_byte and fault_clear_alone_at_each_speed, which read 0x20 alone at every SCK speed. Exception: 570.AIM.269 (WRITE_KEY readback also set when only disable_armed is armed) cannot be closed. disable_armed is set at 0x40 and released by the write to CONTROL at 0x41. Any write path to 0x4F passes 0x41, so disable_armed is never high while addr is 0x4F. The mutant's extra term is always 0, so I believe it is equivalent. No checker or test can see it, and writing one would restate the stimulus.

Agent's note: This run wrote nothing, so the gate's "nothing was written" refusal will repeat. out/ was empty when I started, and ref/ already contains the checks and tests that cover this group. The first three passes of the closure section are in ref/sva/reg_file_sva.sv, and the AI test section is in ref/tb/host_if/test_host_if.py. I could not copy the files into out/ because I have no copy tool. Adding text only to get past the gate would break rule 16, so I did not.

The mutants in the gap list are probably judged against a tree that predates those passes. Before treating them as open, re-run make close_mutate and make mutate with the current ref/ files. Only 570.AIM.269 should remain, as an equivalent mutant (unreachable state).

I could not run anything, so I have not seen the simulator's verdict on this.

The RTL is not in my workspace, so I have not checked 570.AIM.269 against it. A designer who can see it should confirm that disable_armed can never be high at address 0x4F.

## Gate failures

- 1. nothing was written: the checker with its additions (out/sva/reg_file_sva.sv) or the testbench with additions (out/tb_additions/test_host_if.py) is needed

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 15 turns, 581734 in / 14626 out, $0.565; attempt 2: 11 turns, 444877 in / 10669 out, $0.491; attempt 3: 12 turns, 401087 in / 9509 out, $0.469
