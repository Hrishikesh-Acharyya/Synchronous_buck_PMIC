# Judgement of surviving mutants - 2026-12-08 - commit 3cfdea2

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 2; passed lint and sent to triage: 2; judged: 2; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 2 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.951.AIM.480` (high): Writing 0xA7 to DISABLE_KEY (line 951) now sets disable_armed. That is visible on the rdata read at line 571 and in the CONTROL-write disable path at lines 964-968.
- `reg_file.952.AIM.481` (high): Writing 0xD1 to WRITE_KEY (line 952) now sets unlock_armed. That is visible on the rdata read at line 570 and in threshold_reject at line 802.
