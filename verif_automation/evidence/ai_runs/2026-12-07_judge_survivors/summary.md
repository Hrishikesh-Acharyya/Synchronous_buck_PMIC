# Judgement of surviving mutants - 2026-12-07 - commit 96f6a7d

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 2; passed lint and sent to triage: 2; judged: 2; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 2 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.780.AIM.380` (high): CYC_STEP_W is clog2(65)=7, so the mutant at line 780 drops bit 7 of temp_cyc_step. A raw value like 0x90 with live 16 is now seen as a write-back and accepted outside S_OFF (committed at line 872 as clamp 64), whereas the original rejects it.
- `reg_file.781.AIM.379` (high): HICCUP_BASE_W is clog2(1,000,001)=20, so the mutant at line 781 ignores temp_hiccup_full[23:20]. A staged value differing only in those bits counts as a write-back and is committed (clamped, line 873) outside S_OFF, where the original would reject it.
