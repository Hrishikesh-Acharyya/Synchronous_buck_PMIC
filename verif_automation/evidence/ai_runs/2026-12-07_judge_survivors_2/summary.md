# Judgement of surviving mutants - 2026-12-07 - commit 71123fb

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 1; passed lint and sent to triage: 1; judged: 1; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 1 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.571.AIM.413` (high): When disable_armed is set (line 951 arms it on a write of 8'hD1), a read of ADDR_DISABLE_KEY returns 8'hD1 instead of 8'h01 (line 571). That changes the read data seen at the port, so the mutant is observable.
