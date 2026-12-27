# input_debounce

Seeded by tools/traceability/seed.py at commit 9799efe from evidence/ai_runs/2026-12-21_shadow_model_11 (11 clauses); 2 mine_traces runs (10 kept properties). A generated first draft for the designer's review: the requirement boundaries, kind, verify_by and every link are unconfirmed until reviewed - set confirmed: true on a link once checked, retire (never delete) a requirement that is not one, and give each new requirement the number in next_id.

## Forward: requirement -> evidence

Each number is confirmed links only, then (in brackets) with the imported, unconfirmed ones. Asserts: linked assertions. Covers: paired covers hit / total. Tests: testbenches whose run hit a paired cover, and cocotb tests credited through kills. Kills / unique: mutants the assertions caught / that no other requirement's assertions caught. Live: mapped live survivors. Shadow: the shadow model agreed with the RTL on it.

| Id | Verify by | Status | Text | Asserts | Covers | Tests | Kills / unique | Live | Score | Shadow |
|---|---|---|---|---|---|---|---|---|---|---|
| input_debounce.R001 | assertion | active | Disagreement-counter debouncer for a single synchronised fault flag. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_debounce.R002 | assertion | active | Requires the input to hold a new level for a parameterised number of clocks before the ... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_debounce.R003 | assertion | active | and clears the counter on any disagreement, so only a continuously stable input qualifies. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_debounce.R004 | static | active | Asymmetric by default: assert qualification is the longer of the two, | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| input_debounce.R005 | static | active | One instance per flag, parameters overridden at the call site. | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| input_debounce.R006 | cross_module | active | That instance also overrides RESET_VALUE low, since fail-safe for an enable is off, not... | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (-) |
| input_debounce.R007 | assertion | active | ASSERT_CLKS: clocks flag_in must hold high before flag_out asserts | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_debounce.R008 | assertion | active | RELEASE_CLKS: clocks flag_in must hold low before flag_out releases | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_debounce.R009 | assertion | active | RESET_VALUE: value flag_out takes out of reset; | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_debounce.R010 | assertion | active | synchronised comparator flag | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_debounce.R011 | assertion | active | debounced flag to the supervisor | 0 (0) | 0/0 (0/0) | 0 (0) | 0/0 (0/0) | 0 (0) | - (-) | - (yes) |
| input_debounce.D001 | assertion | active | The disagreement counter never exceeds the longer qualification time less one. The coun... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (10/0) | 0 (0) | - (100%) | - (-) |
| input_debounce.D002 | assertion | active | A disagreement count of RELEASE_CLKS or more can only belong to an assert qualification... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (23/2) | 0 (0) | - (100%) | - (-) |
| input_debounce.D003 | assertion | active | The qualification window that earns a flip is spent by it: the disagreement counter cle... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (18/6) | 0 (0) | - (100%) | - (-) |
| input_debounce.D004 | assertion | active | The disagreement counter moves by exactly one of two steps on every edge: +1 while flag... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (12/0) | 0 (0) | - (100%) | - (-) |
| input_debounce.D005 | assertion | active | A release window whose own disagreement counter has reached RELEASE_CLKS - 1, with flag... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (22/3) | 0 (0) | - (100%) | - (-) |
| input_debounce.D006 | assertion | active | An assert window whose own disagreement counter has reached ASSERT_CLKS - 1, with flag_... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (16/1) | 0 (0) | - (100%) | - (-) |
| input_debounce.D007 | assertion | active | With flag_in and flag_out both low there is no transition pending, and the disagreement... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (7/0) | 0 (0) | - (100%) | - (-) |
| input_debounce.D008 | assertion | active | While a transition is pending - flag_in differing from flag_out - and the count is stil... | 0 (1) | 0/0 (1/1) | 0 (2) | 0/0 (28/18) | 0 (0) | - (100%) | - (-) |
| input_debounce.D009 | assertion | active | With flag_in and flag_out both high there is no transition pending, and the disagreemen... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (7/0) | 0 (0) | - (100%) | - (-) |
| input_debounce.D010 | assertion | active | An assert window abandoned past RELEASE_CLKS clocks - flag_in falling back while the co... | 0 (1) | 0/0 (1/1) | 0 (1) | 0/0 (9/0) | 0 (0) | - (100%) | - (-) |

## Requirement detail

### input_debounce.R001

`description` - functional, verify by assertion (shadow status modelled)

> Disagreement-counter debouncer for a single synchronised fault flag.

Aliases: `shadow:2026-12-21_shadow_model_11:C1`, `shadow:2026-12-17_shadow_model_6:C1`
Shadow model: 2026-12-21_shadow_model_11 - modelled; contract at ac47742; 4 seeds x 3000 clocks, 11890 values compared; 0 divergences

### input_debounce.R002

`description` - functional, verify by assertion (shadow status modelled)

> Requires the input to hold a new level for a parameterised number of clocks before the output follows it,

Aliases: `shadow:2026-12-21_shadow_model_11:C2`, `shadow:2026-12-17_shadow_model_6:C2`
Shadow model: 2026-12-21_shadow_model_11 - modelled; contract at ac47742; 4 seeds x 3000 clocks, 11890 values compared; 0 divergences

### input_debounce.R003

`description` - functional, verify by assertion (shadow status modelled)

> and clears the counter on any disagreement, so only a continuously stable input qualifies.

Aliases: `shadow:2026-12-21_shadow_model_11:C3`, `shadow:2026-12-17_shadow_model_6:C3`
Shadow model: 2026-12-21_shadow_model_11 - modelled; contract at ac47742; 4 seeds x 3000 clocks, 11890 values compared; 0 divergences

### input_debounce.R004

`description` - functional, verify by static (shadow not_modelled: A fact about the parameter defaults; the model uses the values the unit was buil)

> Asymmetric by default: assert qualification is the longer of the two,

Aliases: `shadow:2026-12-21_shadow_model_11:C4`, `shadow:2026-12-17_shadow_model_6:C4`

### input_debounce.R005

`description` - functional, verify by static (shadow not_modelled: An elaboration fact about pmic_top.)

> One instance per flag, parameters overridden at the call site.

Aliases: `shadow:2026-12-21_shadow_model_11:C5`, `shadow:2026-12-17_shadow_model_6:C5`

### input_debounce.R006

`description` - functional, verify by cross_module (shadow not_modelled: About the en_from_switch instance in pmic_top; this unit is built with the defau)

> That instance also overrides RESET_VALUE low, since fail-safe for an enable is off, not on.

Aliases: `shadow:2026-12-21_shadow_model_11:C6`, `shadow:2026-12-17_shadow_model_6:C6`

### input_debounce.R007

`param:ASSERT_CLKS` - parameter, verify by assertion (shadow status modelled)

> ASSERT_CLKS: clocks flag_in must hold high before flag_out asserts

Aliases: `shadow:2026-12-21_shadow_model_11:C7`, `shadow:2026-12-17_shadow_model_6:C7`
Shadow model: 2026-12-21_shadow_model_11 - modelled; contract at ac47742; 4 seeds x 3000 clocks, 11890 values compared; 0 divergences

### input_debounce.R008

`param:RELEASE_CLKS` - parameter, verify by assertion (shadow status modelled)

> RELEASE_CLKS: clocks flag_in must hold low before flag_out releases

Aliases: `shadow:2026-12-21_shadow_model_11:C8`, `shadow:2026-12-17_shadow_model_6:C8`
Shadow model: 2026-12-21_shadow_model_11 - modelled; contract at ac47742; 4 seeds x 3000 clocks, 11890 values compared; 0 divergences

### input_debounce.R009

`param:RESET_VALUE` - parameter, verify by assertion (shadow status modelled)

> RESET_VALUE: value flag_out takes out of reset;

Aliases: `shadow:2026-12-21_shadow_model_11:C9`, `shadow:2026-12-17_shadow_model_6:C9`
Shadow model: 2026-12-21_shadow_model_11 - modelled; contract at ac47742; 4 seeds x 3000 clocks, 11890 values compared; 0 divergences

### input_debounce.R010

`port:flag_in` - interface, verify by assertion (shadow status modelled)

> synchronised comparator flag

Aliases: `shadow:2026-12-21_shadow_model_11:C10`, `shadow:2026-12-17_shadow_model_6:C10`
Shadow model: 2026-12-21_shadow_model_11 - modelled; contract at ac47742; 4 seeds x 3000 clocks, 11890 values compared; 0 divergences

### input_debounce.R011

`port:flag_out` - interface, verify by assertion (shadow status modelled)

> debounced flag to the supervisor

Aliases: `shadow:2026-12-21_shadow_model_11:C11`, `shadow:2026-12-17_shadow_model_6:C11`
Shadow model: 2026-12-21_shadow_model_11 - modelled; contract at ac47742; 4 seeds x 3000 clocks, 11890 values compared; 0 divergences

### input_debounce.D001

`mined:2026-12-20_mine_traces_8:M1` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The disagreement counter never exceeds the longer qualification time less one. The count clears on the edge it reaches its window's target (the edge flag_out flips on) and a window keeps one target from start to end, so a value of CNT_MAX or more means a count that ran past its target or was never cleared. Groups 3, 4 and gap 2 time the flips with the checker's own hold_count, so a DUT counter that overruns while flag_out still flips on time passed them.

Aliases: `mined:2026-12-20_mine_traces_8:M1`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_counter_below_cnt_max`
Covers: `input_debounce_sva:c_counter_below_cnt_max` 630229
Tests: suite:host_if, tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D002

`mined:2026-12-20_mine_traces_8:M5` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> A disagreement count of RELEASE_CLKS or more can only belong to an assert qualification in progress, so flag_out is low. A release window clears its count on the edge it reaches RELEASE_CLKS - 1, the edge flag_out falls, so a release count that ran on past its target - or a count left from an assert window after flag_out rose - shows here on the clock it appears, before any flip is mistimed.

Aliases: `mined:2026-12-20_mine_traces_8:M5`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_long_count_is_assert_window`
Covers: `input_debounce_sva:c_long_count_is_assert_window` 10
Tests: tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D003

`mined:2026-12-20_mine_traces_8:M16` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The qualification window that earns a flip is spent by it: the disagreement counter clears on the edge flag_out changes, so the next window, even one that starts on the very next clock with flag_in reversing, has to earn its full qualification time. A count carried over shows here on the flip itself, whatever flag_in does next.

Aliases: `mined:2026-12-20_mine_traces_8:M16`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_counter_clear_on_flip`
Covers: `input_debounce_sva:c_counter_clear_on_flip` 630234
Tests: suite:host_if, tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D004

`mined:2026-12-20_mine_traces_8:M22` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> The disagreement counter moves by exactly one of two steps on every edge: +1 while flag_in keeps disagreeing below the window's target, or back to 0 on agreement or at the target. It never holds a non-zero count, never skips and never decrements, so a window's length is the count of consecutive disagreeing clocks, which is what the qualification time measures.

Aliases: `mined:2026-12-20_mine_traces_8:M22`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_counter_steps_or_clears`
Covers: `input_debounce_sva:c_counter_steps_or_clears` 4411618
Tests: suite:host_if, tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D005

`mined:2026-12-21_mine_traces_9:M13` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> A release window whose own disagreement counter has reached RELEASE_CLKS - 1, with flag_in still low against flag_out high, releases flag_out on the next edge. This ties the DUT's counter, which the header names, to the flip it times: the flip-timing groups use the checker's own hold_count, so a counter whose terminal count stopped producing the flip, or a flip compare that read some other count, showed only where the two models disagreed.

Aliases: `mined:2026-12-21_mine_traces_9:M13`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_release_terminal_count_flips`
Covers: `input_debounce_sva:c_release_terminal_count_flips` 315109
Tests: suite:host_if, tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D006

`mined:2026-12-21_mine_traces_9:M14` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> An assert window whose own disagreement counter has reached ASSERT_CLKS - 1, with flag_in still high against flag_out low, asserts flag_out on the next edge - the counter's terminal count is the qualification the header describes. Complements the release form and a_counter_clear_on_flip, which reads the counter after a flip but not the flip a terminal count owes.

Aliases: `mined:2026-12-21_mine_traces_9:M14`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_assert_terminal_count_flips`
Covers: `input_debounce_sva:c_assert_terminal_count_flips` 315125
Tests: suite:host_if, tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D007

`mined:2026-12-21_mine_traces_9:M15` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> With flag_in and flag_out both low there is no transition pending, and the disagreement counter is cleared on the next edge whatever it held, so a later assert must earn its whole ASSERT_CLKS from zero. A counter that kept or advanced a count through agreement would let separated glitches add up into a false assert - the false shutdown the header guards against.

Aliases: `mined:2026-12-21_mine_traces_9:M15`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_agree_low_clears_counter`
Covers: `input_debounce_sva:c_agree_low_clears_counter` 2
Tests: tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D008

`mined:2026-12-21_mine_traces_9:M16` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> While a transition is pending - flag_in differing from flag_out - and the count is still below the pending direction's target less one, the disagreement counter advances by exactly one each edge. Together with the clear on agreement and the flip at the terminal count, this pins the DUT's counter to the number of consecutive disagreeing clocks, which is what the qualification time measures.

Aliases: `mined:2026-12-21_mine_traces_9:M16`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_counter_counts_disagreement`
Covers: `input_debounce_sva:c_counter_counts_disagreement` 3781386
Tests: suite:host_if, tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D009

`mined:2026-12-21_mine_traces_9:M18` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> With flag_in and flag_out both high there is no transition pending, and the disagreement counter is cleared on the next edge, so a later release must earn its whole RELEASE_CLKS from zero and short low glitches on a faulted flag cannot add up into a false release.

Aliases: `mined:2026-12-21_mine_traces_9:M18`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_agree_high_clears_counter`
Covers: `input_debounce_sva:c_agree_high_clears_counter` 1
Tests: tb:input_debounce_tb; through kills: 0 cocotb tests

### input_debounce.D010

`mined:2026-12-21_mine_traces_9:M20` - derived, verify by assertion (mine_traces verdict intended, kept by its gate)

> An assert window abandoned past RELEASE_CLKS clocks - flag_in falling back while the count is already at or above the release target - clears the count on the next edge. A count carried over would already meet the release target and could flip flag_out with no release window behind it, which is the sharpest form of the glitch-accumulation the clear on agreement exists to stop.

Aliases: `mined:2026-12-21_mine_traces_9:M20`
Assertions (imported, unconfirmed unless marked): `input_debounce_sva:a_abandoned_assert_count_cleared`
Covers: `input_debounce_sva:c_abandoned_assert_count_cleared` 1
Tests: tb:input_debounce_tb; through kills: 0 cocotb tests

## Backward: evidence -> requirements

Requirements in brackets trace through imported, unconfirmed links only.

| Evidence | Kind | Section | Hits | Kills | Requirements |
|---|---|---|---:|---:|---|
| `a_ASSERT_and_RELEASE_work` | assertion | handwritten |  | 43 | **none** |
| `a_abandoned_assert_count_cleared` | assertion | trace_mined |  | 9 |  (input_debounce.D010) |
| `a_agree_high_clears_counter` | assertion | trace_mined |  | 7 |  (input_debounce.D009) |
| `a_agree_low_clears_counter` | assertion | trace_mined |  | 7 |  (input_debounce.D007) |
| `a_assert_terminal_count_flips` | assertion | trace_mined |  | 16 |  (input_debounce.D006) |
| `a_counter_below_cnt_max` | assertion | trace_mined |  | 10 |  (input_debounce.D001) |
| `a_counter_clear_on_flip` | assertion | trace_mined |  | 18 |  (input_debounce.D003) |
| `a_counter_counts_disagreement` | assertion | trace_mined |  | 28 |  (input_debounce.D008) |
| `a_counter_steps_or_clears` | assertion | trace_mined |  | 12 |  (input_debounce.D004) |
| `a_flag_out_faithful` | assertion | handwritten |  | 0 | **none** |
| `a_flag_out_qualified` | assertion | handwritten |  | 34 | **none** |
| `a_flag_out_takes_RESET` | assertion | handwritten |  | 6 | **none** |
| `a_gap1_counter_clear_in_reset` | assertion | gap_closure |  | 5 | **none** |
| `a_gap2_flag_out_qualified_strict` | assertion | gap_closure |  | 39 | **none** |
| `a_long_count_is_assert_window` | assertion | trace_mined |  | 23 |  (input_debounce.D002) |
| `a_release_terminal_count_flips` | assertion | trace_mined |  | 22 |  (input_debounce.D005) |
| `a_window_abandoned` | assertion | handwritten |  | 8 | **none** |
| `c_ASSERT_works` | cover | handwritten | 315125 |  | **none** |
| `c_RELEASE_works` | cover | handwritten | 315109 |  | **none** |
| `c_abandoned_assert_count_cleared` | cover | trace_mined | 1 |  |  (input_debounce.D010) |
| `c_agree_high_clears_counter` | cover | trace_mined | 1 |  |  (input_debounce.D009) |
| `c_agree_low_clears_counter` | cover | trace_mined | 2 |  |  (input_debounce.D007) |
| `c_assert_terminal_count_flips` | cover | trace_mined | 315125 |  |  (input_debounce.D006) |
| `c_counter_below_cnt_max` | cover | trace_mined | 630229 |  |  (input_debounce.D001) |
| `c_counter_clear_on_flip` | cover | trace_mined | 630234 |  |  (input_debounce.D003) |
| `c_counter_counts_disagreement` | cover | trace_mined | 3781386 |  |  (input_debounce.D008) |
| `c_counter_steps_or_clears` | cover | trace_mined | 4411618 |  |  (input_debounce.D004) |
| `c_flag_out_faithful` | cover | handwritten | 31461524 |  | **none** |
| `c_flag_out_qualified` | cover | handwritten | 630234 |  | **none** |
| `c_flag_out_takes_RESET` | cover | handwritten | 1259 |  | **none** |
| `c_gap1_counter_clear_in_reset` | cover | gap_closure | 1259 |  | **none** |
| `c_gap2_flag_out_qualified_strict` | cover | gap_closure | 630234 |  | **none** |
| `c_long_count_is_assert_window` | cover | trace_mined | 10 |  |  (input_debounce.D002) |
| `c_release_terminal_count_flips` | cover | trace_mined | 315109 |  |  (input_debounce.D005) |
| `c_window_abandoned` | cover | handwritten | 630232 |  | **none** |
