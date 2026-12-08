# Judgement of surviving mutants - 2026-12-08 - commit fbb2fca

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 1; passed lint and sent to triage: 1; judged: 1; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 1 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.922.AIM.520` (high): If a key write (lines 951-952) lands on the clock where arm_timer is all ones, the write overrides the expiry clear. The original wraps to 0 and gets a full timeout. The mutant stays at all ones, so the key lapses one cycle later (lines 922-927). A CONTROL disable in that window is honoured in the original and ignored in the mutant, which changes spi_enable.
