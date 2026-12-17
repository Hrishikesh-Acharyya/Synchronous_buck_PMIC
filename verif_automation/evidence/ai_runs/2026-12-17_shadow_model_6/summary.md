# Shadow model of `input_debounce` - 2026-12-17 - commit a92ea22

Scratch run: `2026-12-17_235006_shadow_model`. Models: not reported. Gate: **passed**. Harness: seeds 1 to 4, 3000 clocks each, 11890 values compared, 121 left undefined (None), 5.6 s.

| Clause | Source | Status |
|---|---|---|
| C1 | description | modelled |
| C2 | description | modelled |
| C3 | description | modelled |
| C4 | description | not_modelled |
| C5 | description | not_modelled |
| C6 | description | not_modelled |
| C7 | param:ASSERT_CLKS | modelled |
| C8 | param:RELEASE_CLKS | modelled |
| C9 | param:RESET_VALUE | modelled |
| C10 | port:flag_in | modelled |
| C11 | port:flag_out | modelled |

- C1: "Disagreement-counter debouncer for a single synchronised fault flag." - A counter of consecutive clocks on which flag_in disagrees with flag_out (C2, C3).

- C2: "Requires the input to hold a new level for a parameterised number of clocks before the output follows it," - flag_out changes to flag_in on the clock that samples the new level for the ASSERT_CLKS-th clock in a row (rising, C7) or the RELEASE_CLKS-th (falling, C8); the count starts again there.

- C3: "and clears the counter on any disagreement, so only a continuously stable input qualifies." - Any clock that samples flag_in back at flag_out's level ends the run and empties the counter, so a qualification needs an unbroken run.

- C4: "Asymmetric by default: assert qualification is the longer of the two," - A fact about the parameter defaults; the model uses the values the unit was built with (C7, C8).

- C5: "One instance per flag, parameters overridden at the call site." - An elaboration fact about pmic_top.

- C6: "That instance also overrides RESET_VALUE low, since fail-safe for an enable is off, not on." - About the en_from_switch instance in pmic_top; this unit is built with the default RESET_VALUE, modelled by C9.

- C7: "ASSERT_CLKS: clocks flag_in must hold high before flag_out asserts" - The rising threshold of C2.

- C8: "RELEASE_CLKS: clocks flag_in must hold low before flag_out releases" - The falling threshold of C2.

- C9: "RESET_VALUE: value flag_out takes out of reset;" - flag_out shows RESET_VALUE from the first clock out of reset until a qualification (C2) changes it, the counter starting empty there. The contract never states flag_out on a clock that samples rst_n low, so it is None there.

- C10: "synchronised comparator flag" - Sampled on every clock for C2 and C3.

- C11: "debounced flag to the supervisor" - As C2, C3 and C9.

## Divergence classes in the last harness run

None: the model and the RTL agree on every compared value.

Agent's note: Written from the contract alone. Readings taken where the contract is not exact: the counter counts consecutive clocks that sample flag_in at the level flag_out does not show, and any agreeing clock empties it; flag_out follows on the clock that samples the new level for the ASSERT_CLKS-th (rising) or RELEASE_CLKS-th (falling) clock in a row; flag_out shows RESET_VALUE from the first clock out of reset. The contract never states flag_out on a clock that samples rst_n low, so the model returns None there.

Agent use - a cloud agent session standing in for the repo agent command (see command.txt) - (API-equivalent cost, a subscription is not billed per token): request 1: None turns, 0 in / 0 out, $0
