# qualitech-opportunity-intelligence

A single Claude Code Skill package: `qualitech-personal-opportunity-intelligence`.

A0 personal opportunity-intelligence layer for Anupong at Qualitech PLC — finds, extracts,
verifies, deduplicates, filters, prioritizes, and briefs commercial opportunities across NDT,
PIS-A, PIS-B, MES, and LAB, ahead of the governed A1–A7 Tender Control Tower.

See `qualitech-personal-opportunity-intelligence/SKILL.md` for the full spec, and
`qualitech-personal-opportunity-intelligence/tests/test_regressions.py` for the 12 required
regression proofs (`python3 -m pytest qualitech-personal-opportunity-intelligence/tests/ -v`).

## Install

```bash
cp -r qualitech-personal-opportunity-intelligence ~/.claude/skills/
```

## Status

Built from the Master Brief v2.0 spec. The A1–A7 handoff
(`qualitech-personal-opportunity-intelligence/references/tender-control-handoff.md`) is a stub —
no existing `qualitech-tender-control-tower` repo/skill was found to integrate with at build time.
The service taxonomy (`references/service-taxonomy.md`) is seed content pending Qualitech's actual
governed definitions — treat any taxonomy fit judgment as `PROXY`, not `CONFIRMED`, until replaced.
