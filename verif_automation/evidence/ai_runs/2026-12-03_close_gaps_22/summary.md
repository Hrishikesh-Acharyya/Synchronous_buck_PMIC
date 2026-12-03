# Gap closure for `pmic_top` - 2026-12-03 - commit d5b74e3

Scratch run: `2026-12-03_210952_close_gaps`. Models: claude-sonnet-5-5. Gate: **FAILED**.

| Group | Mutants | Outcome | Checks |
|---|---|---|---|
| 1 | pmic_top.453.CST.1, pmic_top.454.CST.1, pmic_top.455.STK.1, pmic_top.455.STK.2, pmic_top.455.VNG.1, pmic_top.456.STK.1, pmic_top.456.STK.2, pmic_top.456.VNG.1, pmic_top.457.STK.1, pmic_top.457.STK.2 | unclosable | - |

- group 1: I wrote no checker and no stimulus. The ten mutants are all in the g_no_telemetry branch of pmic_top, which is elaborated only when TELEMETRY_EN=0. The mutation run uses the TELEMETRY_EN=1 build, so none of these lines exist in the design it simulates. A checker or testbench group in that build has nothing to observe, so no new checker could kill these mutants. The testbench already supports TELEMETRY_EN=0, and its rf_* probes are tied to the defaults in that build. The designer's own decision names the fix: add tb_top_notel to pmic_top's mutation target. That is a mutation-target configuration change, outside the two files I may write. Writing a checker only to make a mutant die, or one that restates the testbench's tie-offs, would break rule 16. Stimulus needed: No new stimulus is needed. The mutation run has to elaborate the TELEMETRY_EN=0 build (tb_top_notel) so the existing pins-only sequence and the existing checker cover the g_no_telemetry lines. Once that build is in the mutation target, whether the existing checks kill these mutants can be judged, and any that survive can be re-triaged.

Agent's note: No files were written, on purpose. The earlier refusal ("nothing was written") applies because this gap has no checker or stimulus fix. It is a build-configuration gap. The faults are the g_no_telemetry constants and defaults: 1'b0 and 1'b1 swapped, and trip_run, trip_ss and max_strikes stuck or inverted. They exist only with TELEMETRY_EN=0, and the mutation run builds TELEMETRY_EN=1. I could not check the existing SVA checker against those mutants. Its TELEMETRY_EN parameter is the only link between the two builds I found, and it asserts !MISO when TELEMETRY_EN is 0. That may catch some of them once the notel build is mutated. If the gate requires a file for this module, promote nothing for group 1. Re-run the mutation with tb_top_notel added to the target instead.

## Gate failures

- 1. nothing was written: the checker with its additions (out/sva/pmic_top_sva.sv) or the testbench with additions (out/tb_additions/pmic_top_tb.v) is needed

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: 4 turns, 28935 in / 1425 out, $0.053; attempt 2: 4 turns, 42834 in / 1285 out, $0.054; attempt 3: 4 turns, 44895 in / 1408 out, $0.039
