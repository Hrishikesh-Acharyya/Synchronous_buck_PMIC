# Judgement of surviving mutants - 2026-12-08 - commit 8ad04a7

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 1; passed lint and sent to triage: 1; judged: 1; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 1 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.571.AIM.506` (high): Line 571 drives rdata for a read of ADDR_DISABLE_KEY. After a valid key write sets disable_armed (line 951), the read returns 0x01 originally and 0x40 in the mutant, so the read data differs at the port.
