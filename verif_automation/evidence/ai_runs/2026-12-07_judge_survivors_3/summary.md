# Judgement of surviving mutants - 2026-12-07 - commit c31e881

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 1; passed lint and sent to triage: 1; judged: 1; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 1 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.560.AIM.417` (high): rdata is a port. At line 560, when rd_first is high with addr 0x1E, the mutant returns the live timestamp_ms[7:0] instead of the frozen fault_time[7:0]. The two differ whenever the counter has moved on since the fault, and rd_first can start a read at any address (lines 282-286).
