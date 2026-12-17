# Contract expansion for `pgood_gen` - 2026-12-17 - commit 8bb66f8

Scratch run: `2026-12-17_194939_expand_checkers`. Models: not reported. Gate: **passed**.

| Clause | Source | Status | Existing | Added |
|---|---|---|---|---|
| C1 | description | added | a_pgood_assertion, a_pgood_low_until_timed_qualified, a_qualify_counter_matches_pwm_sync_falls | a_pgood_asserts_when_qualified, c_pgood_asserts_when_qualified |
| C2 | description | already_checked | a_pgood_drops_immediately | - |
| C3 | description | already_checked | a_pgood_low_until_timed_qualified, a_pgood_drops_immediately | - |
| C4 | param:PGOOD_DELAY_CYCLES | already_checked | a_qualify_counter_matches_pwm_sync_falls, a_qualify_counter_resets, a_run_counter_advances_on_pwm_fall, a_pgood_low_until_timed_qualified | - |
| C5 | param:PGOOD_DELAY_W | static | - | - |
| C6 | port:run_active | cross_module | - | - |

- C1: "Asserts PGOOD once the output comparator has reported a good rail continuously for a qualifying period while the supervisor is regulating," - The existing assertions hold only that PGOOD high implies a served qualifying period. The new one holds the other direction: when the checker's own count of pwm_sync falling edges (model_qual_count) is at QUAL_CYCLES and pgood_comp and run_active are high, PGOOD is high on the same edge. A PGOOD that never asserts, or asserts late, now fails an assertion instead of only losing a cover.

- C2: "and drops it immediately when either condition fails." - a_pgood_drops_immediately: either live condition low implies PGOOD low on the same edge.

- C3: "so assertion is deliberately slow and deassertion deliberately immediate: a load must be handed back to the LDO before the rail collapses, not after." - Slow: PGOOD stays low until the externally timed count is reached. Immediate: same-edge deassert, no clock of latency.

- C4: "switching cycles the rail must be continuously good before PGOOD asserts." - The count is timed in pwm_sync falling edges by a checker-owned model, restarts on any dip, and gates PGOOD.

- C5: "width of the qualifying counter, derived so a call-site override cannot truncate it" - An elaboration-time fact about a width; no clocked assertion expresses it. A truncated counter would in any case show as a mismatch in a_qualify_counter_matches_pwm_sync_falls.

- C6: "high only while the supervisor is in S_RUN" - A promise about the supervisor's output, not about pgood_gen; it belongs in the supervisor or pmic_top checker.

## New covers on the real RTL

| Cover | Hits |
|---|---:|
| c_pgood_asserts_when_qualified | 55 |

Assertions armed: 9 before, 10 after. Covers hit: 9 of 9 before, 10 of 10 after. Testbench verdict: PASS (was PASS).

## Checker additions

```diff
--- a/sva/status/pgood_gen_sva.sv
+++ b/sva/status/pgood_gen_sva.sv
@@ -403,4 +403,60 @@
 
 
+/*
+////////////////////////////////////////////////////////////////////////////////
+
+Section: CONTRACT-EXTRACTED CHECKERS
+         Clause C1 of the pgood_gen contract, as make contract extracts it
+         from the module header, parameters and ports. Added by the
+         expand_checkers task; everything above this banner - the handwritten
+         groups 1 to 6 and the gap-closure groups 7 to 9 - is unchanged.
+
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+/*
+Purpose: PAC(Property, Assertion, Cover) Group 10 (contract clause C1):
+         QUALIFIED MEANS ASSERTED. The slow assert is also sufficient: the
+         contract says PGOOD "asserts once the output comparator has reported
+         a good rail continuously for a qualifying period while the
+         supervisor is regulating". Groups 3 and 8 hold only the other
+         direction - PGOOD high implies the period was served - so a PGOOD
+         stuck low passed every assertion and showed only as a lost cover.
+
+         Once the checker's own count of pwm_sync falling edges
+         (model_qual_count, group 7) has reached QUAL_CYCLES while the rail
+         is good and the supervisor is in S_RUN, PGOOD must be high on that
+         same edge. Deassertion is immediate on either live condition, so the
+         qualified state with both conditions high leaves no clock in which
+         PGOOD may still be low.
+
+         The cover is the antecedent: a qualified rail with both live
+         conditions high, the state the testbench must hold PGOOD in.
+*/
+
+property p_pgood_asserts_when_qualified;
+
+  @(posedge clk) disable iff (!rst_n)
+    ((model_qual_count == QUAL_CYCLES) && pgood_comp && run_active) |-> PGOOD;
+
+endproperty
+
+a_pgood_asserts_when_qualified: assert property (p_pgood_asserts_when_qualified)
+  else begin
+
+    sva_pkg::note_failure($sformatf(
+     "a_pgood_asserts_when_qualified: PGOOD low with %0d pwm_sync falling edges counted, pgood_comp = %b, run_active = %b",
+     model_qual_count, pgood_comp, run_active));
+
+  end
+
+c_pgood_asserts_when_qualified: cover property (@(posedge clk) disable iff (!rst_n)
+  (model_qual_count == QUAL_CYCLES) && pgood_comp && run_active);
+
+/*
+////////////////////////////////////////////////////////////////////////////////
+*/
+
+
 endmodule
 
```

Agent's note: The contract's sentence on assertion was checked in one direction only; C1 adds the other. No other clause was missing.

Agent use (API-equivalent cost, a subscription is not billed per token): attempt 1: None turns, 0 in / 0 out, $0
