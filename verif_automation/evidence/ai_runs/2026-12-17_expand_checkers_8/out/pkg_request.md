# Request: pre-debounce and comparator nets on pmic_top_sva

Clauses C4 to C6 of the pmic_top contract are about which nets pass through
input_debounce and which do not. The checker sees only the debounced nets, so
none of the three can be checked from its ports.

- Ports: `input wire logic OTP_sync, UVLO_sync, latch_stat_sync,
  en_from_switch_sync` (C4), `CP_sync` (C5) and `PGOOD_comp_sync` (C6) on
  `pmic_top_sva`. Each is a net of pmic_top's own scope, so the existing
  `.*` in both binds (`sva/bind_sva.sv`, `tb/top/pmic_top/bind_top_only.sv`)
  would connect them; no `dut_` internal and no bind change is needed.
- Optional, for C17 to C21: the five LED pins as ports, the same way, if the
  designer wants the pin-level indicator map checked on every edge as well
  as by the cocotb model, which the checker's header gives it to today.

With them, C4 becomes "a synchronised fault that clears before the debounce
qualifies it never takes En down", C5 "the fault window samples CP_sync
itself", and C6 "PGOOD falls on the edge after PGOOD_comp_sync falls while
regulating".

Why nothing existing will do: the debounced nets show only what the
supervisor saw, not what it was spared. This request is for the designer to
weigh against the header's choice of ports; nothing was changed.
