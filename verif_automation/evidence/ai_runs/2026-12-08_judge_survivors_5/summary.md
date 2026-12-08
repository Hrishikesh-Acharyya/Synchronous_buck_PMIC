# Judgement of surviving mutants - 2026-12-08 - commit 8ac3cd8

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 2; passed lint and sent to triage: 2; judged: 2; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 2 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.743.AIM.503` (high): A transaction dirtying only temp_dirty[5] is rejected by line 804 (any && !all) and sets write_rejected; with the mutant hiccup_any is 0, so it is accepted silently and write_rejected is cleared (lines 858-866). This is visible in STATUS bit 7.
- `reg_file.745.AIM.504` (high): A transaction dirtying only temp_dirty[9] is rejected by line 805 and sets write_rejected; with the mutant clean_any is 0, so the partial write is accepted and write_rejected is cleared instead. This is visible in STATUS bit 7.
