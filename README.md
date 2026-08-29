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
required regression proofs. The Tower carries two further suites:
`tests/test_tor_extraction.py` (14 tests over the real rate card and TOR requirement extractor)
and `tests/test_pv_certification_workload.py` (28 tests over the bottom-up pressure-vessel
certification cost model) — 54 tests in that package.

Working rules for anyone changing either skill are in `CLAUDE.md`.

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
judgment as `PROXY`, not `CONFIRMED`, until replaced.

The Tower's rate card (`qualitech-tender-control-tower/references/rate-card.md` /
`scripts/rate_card.py`) is now wired to real sourced data: Qualitech's actual 2025 LAB price list,
real filled-in labor day rates from a submitted RBI bid workbook, and standard commercial
parameters. NDT field-team day rates (IRIS, PAUT, ECT, RFT, etc.) are still explicitly `None` —
the source workbook itself leaves them blank pending Qualitech filling in real numbers, so the
code refuses to fabricate them. The TOR requirement extractor
(`qualitech-tender-control-tower/scripts/tor_requirement_extractor.py`) is built and verified
against an actual PTT TOR document (including that document's real PDF-extraction quirks) and
pulls six numeric requirement patterns; anything outside those six still needs a human/LLM read of
the TOR text.
