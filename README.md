# qualitech-opportunity-intelligence

Two Claude Code Skill packages for Qualitech PLC's tender pipeline, designed to hand off to each
other:

- **`qualitech-personal-opportunity-intelligence`** (A0) — personal opportunity-intelligence layer
  for Anupong. Finds, extracts, verifies, deduplicates, filters, prioritizes, and briefs commercial
  opportunities across NDT, PIS-A, PIS-B, MES, and LAB, ahead of the governed A1–A7 process.
- **`qualitech-tender-control-tower`** (A1–A7) — the governed downstream pipeline: Intake,
  Strategy, Costing + Technical (parallel), Commercial, Independent QA, Submission Readiness. Runs
  only after the user gives the literal instruction `Start A1` for a specific opportunity that A0
  handed off.

See each skill's `SKILL.md` for the full spec, and each `tests/test_regressions.py` for its 12
required regression proofs.

## Install

```bash
cp -r qualitech-personal-opportunity-intelligence ~/.claude/skills/
cp -r qualitech-tender-control-tower ~/.claude/skills/
```

## Testing

Each skill's package is internally named `scripts`, so run each suite as its own invocation
(don't collect both in one pytest session — see the note at the top of each `tests/test_regressions.py`):

```bash
(cd qualitech-personal-opportunity-intelligence && python3 -m pytest tests/test_regressions.py -v)
(cd qualitech-tender-control-tower && python3 -m pytest tests/test_regressions.py -v)
```

## Status

Built from the Master Brief v2.0 spec plus a follow-up request to build the Tower. The two skills'
handoff contract is live and cross-referenced
(`qualitech-personal-opportunity-intelligence/references/tender-control-handoff.md` ↔
`qualitech-tender-control-tower/references/handoff-intake.md`) — keep both in lockstep if either
changes.

The service taxonomy (`qualitech-personal-opportunity-intelligence/references/service-taxonomy.md`)
is still seed content pending Qualitech's actual governed definitions — treat any taxonomy fit
judgment as `PROXY`, not `CONFIRMED`, until replaced. The Tower's costing/technical/commercial
logic is likewise built on placeholder line-item and requirement shapes; wire in Qualitech's real
rate cards and TOR requirement extraction before using it on a live tender.
