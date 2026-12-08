# Judgement of surviving mutants - 2026-12-08 - commit 22a99be

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 1; passed lint and sent to triage: 1; judged: 1; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 1 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.951.AIM.428` (high): Line 951 sets disable_armed from the key compare, and the mutant forces 0 when it is already armed. A second correct-key write to ADDR_DISABLE_KEY before txn end (arm cleared at 988-990) or the 920-929 timeout would disarm, so a later CONTROL write at 964 would not issue the disable. This shows at the ports through STATUS, CONTROL and DISABLE_KEY readback and spi_enable.
