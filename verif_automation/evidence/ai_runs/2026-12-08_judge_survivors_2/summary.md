# Judgement of surviving mutants - 2026-12-08 - commit ac3c03f

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 1; passed lint and sent to triage: 1; judged: 1; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 1 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.802.AIM.444` (medium): The arm_timer counts while unlock_armed is set (l.920-922) and unlock_armed clears only on the edge after &arm_timer (l.924-927). An integrity_OK commit (l.854) on the clock when &arm_timer is true and the key is still armed is accepted in the original but rejected by the mutant. That changes write_rejected and the threshold registers, so it is not provably unreachable.
