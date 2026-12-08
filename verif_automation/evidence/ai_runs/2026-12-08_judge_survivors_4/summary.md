# Judgement of surviving mutants - 2026-12-08 - commit 5fb0d64

Agent: Claude Code (claude -p), read-only; model(s): claude-sonnet-5-5
Mutants listed: 4; passed lint and sent to triage: 4; judged: 4; judged equivalent with high confidence: 0; untriaged: 0

| Chunk | Mutants | Outcome | Note |
|---|---:|---|---|
| 001_reg_file | 4 | ok | 0 judged equivalent (high confidence) |

## Judged equivalent (high confidence)

None.

## Judged a real gap - the edit changes behaviour and no test noticed

- `reg_file.397.AIM.494` (high): TRIP_W=6 (clog2(33)), so a write of 0x40/0x80/0xC0 to temp_trip_run (8-bit, line 208) has zero low 6 bits: the original saturates to WINDOW_RUN=16 (line 398), the mutant gives 1, and trip_run is a port.
- `reg_file.412.AIM.495` (high): TRIP_W=6, so a write of 0x40/0x80/0xC0 to temp_trip_ss gives 32 in the original (line 413) but 1 in the mutant (line 412), which changes the trip_ss output.
- `reg_file.472.AIM.497` (high): CYC_STEP_W=7 (clog2(65)), so a write of 0x80 has zero low 7 bits: the original saturates to 64 (line 473), the mutant gives 1 (line 472), and cycles_per_step differs.
- `reg_file.489.AIM.498` (high): At 50 MHz, HICCUP_BASE_MAX_CLKS=1,000,000 and HICCUP_BASE_W=20, while temp_hiccup_full is 24 bits (line 734). A value such as 0x100000 has zero low 20 bits, so the original saturates to the max and the mutant gives the min (50000) on hiccup_base.
