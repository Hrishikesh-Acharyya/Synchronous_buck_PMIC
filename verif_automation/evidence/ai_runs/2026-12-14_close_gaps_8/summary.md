# Gap closure for `pmic_top` - 2026-12-14 - commit 621fbdd

Scratch run: `2026-12-14_142301_close_gaps`. Models: not reported. Gate: **FAILED**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.457.STK.2 | needs_stimulus | - |
| 2 | pmic_top.350.AIM.107 | unclosable | - |
| 3 | pmic_top.300.AIM.190, pmic_top.300.AIM.221, pmic_top.302.AIM.155, pmic_top.302.AIM.267, pmic_top.302.AIM.352 | stimulus_added | hiccup_cool_down_exact_each_level, hiccup_cool_down_max_base_top_level |

- group 1: The mutant sits in the g_no_telemetry branch, elaborated only when TELEMETRY_EN=0. The mutation run builds tb_top (TELEMETRY_EN=1), where that branch does not exist, so no test in this file can reach it; in the notel build only reset_is_safe runs, since every other test needs SPI and carries skip=not TELEMETRY. Stimulus needed: Add the tb_top_notel build to pmic_top's mutation target, and run in it a test without SPI (decorated to run when TELEMETRY is 0) that holds a persistent overcurrent on the reset timers (5 ms base: 10 ms and 20 ms cool-downs) and checks that the latch trips exactly at the third strike and not later. Caveat: if STRIKE_W is 2 bits, all-ones equals MAX_STRIKES_DEFAULT = 3 and the mutant is equivalent.

- group 2: A z on MISO outside the read-data phase reads as 0 in Verilator's 2-state simulation, the same value the design drives, so no cocotb test or bound assertion in the Verilator run can tell them apart. It is visible only in a 4-state simulator: the mutation target needs the Icarus iv_top flow, whose miso_xz monitor flags z/x on MISO.

- group 3: Each cool-down is timed at the pins, from En's fall at the trip to its rise at the retry, in clocks, and compared exactly with (base << strike level) + a fixed 2-clock retry latency. hiccup_cool_down_exact_each_level holds the overcurrent, so every retry trips again in its soft start, and measures strike 1 and 2 on the fast 1 ms base and then, after a reset, on an odd host base of 60 001 clocks, before checking the latch. A base handed over one clock short or long moves a cool-down by 2**level clocks; a hiccup_done registered once more moves every one by 1 clock. hiccup_cool_down_max_base_top_level takes strike 1, has the host write the largest legal base (1 000 000 clocks, 20 ms) in S_OFF, then times the strike-2 cool-down: it must be 4 000 002 clocks. A base capped at 5 ms gives 1 000 002, and a counter sized from the 5 ms default cannot reach 4 000 000. Both pass on the real RTL (trial runs: 100002/200002, 120004/240006 and 4000002 clocks).

Agent's note: The 2-clock retry latency is pinned from the unmodified design's run; the claim it rests on is that it is the same at every strike level and base, which the runs confirm. Suspected issue for the designer (kept out of out/): with the legal 20 ms host base and a persistent overcurrent, the latching third entry makes hiccup_timer_sva's a_contract_interval_fits fail ('interval 8000000 clocks (base 1000000, strike 3) does not fit a 22-bit counter'). Either the timer is started or presented on the latching entry, or the contract is checked without a start request. hiccup_cool_down_max_base_top_level therefore releases the overcurrent after the strike-2 trip. Groups 1 and 2 need changes to the mutation target (tb_top_notel, iv_top), not to this test file.

## Gate failures

- 1. wrote a path that is not allowed: out/tb_additions/test_pmic_top.py
