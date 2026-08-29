# Qualitech Opportunity Intelligence — working instructions

Two Claude Code Skill packages for Qualitech PLC's tender pipeline. Read this before changing
anything in either skill.

## What lives here

| Path | Stage | Role |
|------|-------|------|
| `qualitech-personal-opportunity-intelligence/` | A0 | Finds, extracts, verifies, deduplicates, filters, prioritises and briefs commercial opportunities across NDT, PIS-A, PIS-B, MES and LAB. |
| `qualitech-tender-control-tower/` | A1–A7 | Turns one human-authorised opportunity into a costed, technically compliant, independently QA'd, submission-ready package. |

The two hand off to each other through a contract that is written down twice and must stay in
lockstep: `qualitech-personal-opportunity-intelligence/references/tender-control-handoff.md` ↔
`qualitech-tender-control-tower/references/handoff-intake.md`. Change one, change the other.

## Non-negotiables

These are the rules the whole design rests on. Breaking one produces output that looks right and
is not trustworthy, which is worse than no output.

**Quality over speed.** A slower answer that is traceable beats a fast one that is plausible.
There is no deadline in this repo worth a fabricated number.

**Never invent a number.** Every quantity carries an evidence label:

- `CONFIRMED` — counted from a client document, a signed rate card, or an executed contract
- `ASSUMPTION` — engineering or commercial judgment, stated plainly so it can be challenged
- `TBC` — depends on an answer that has not arrived

A `TBC` quantity is reported as a **band**, never collapsed to a point estimate to make a table
look finished. A rate that does not exist returns `None` — never `0`, never another role's rate.
`scripts/rate_card.py` deliberately returns `None` for NDT field-team day rates because the source
workbook leaves them blank.

**Sell rates are not costs.** `rate_card.py` holds what Qualitech *charges*. Those figures already
contain overhead and margin. Using them in a cost build prices the margin twice — on
PR.1121000933 it inflated desk labour from ฿1.99M to ฿4.88M. Use
`pv_certification_workload.role_hourly_rate(role, "blended_cost")`. The opposite error is just as
real: a ฿1,300/man-day "weighted average" is a labourer rate and makes engineering look free.

**No lump sums where tasks can be decomposed.** If a scope can be broken into per-unit tasks with
named code bases, break it. A blended per-vessel or per-item rate hides the mix, and the mix is
what decides whether a bid wins at a profit or wins at a loss.

**The skills run the process; a human makes the call.** Nothing in this repo writes
`bid_decision`, resolves a `CONDITIONAL_GO` condition, silently fixes an A6 finding, or performs a
submission. A0's `A1_PREPARED` is not authorisation; the Tower starts only on the literal
instruction `Start A1`.

## Pressure-vessel certification scopes

`qualitech-tender-control-tower/scripts/pv_certification_workload.py` is the A3 cost engine for any
scope where a วุฒิวิศวกร has to certify a population of existing vessels. Built against PTT
PR.1121000933 (994 vessels, Rayong GSP, one-lot delivery at D+90).

It decomposes the work into ten tasks with named code bases — ASME VIII Div 1 UG-27/UG-32/UG-36…42,
ASME IX QW-201/QW-301/QW-484, ASME II-D, API 510 §5/§7/§8, API 574 — with per-vessel norms that
scale with how much documentation survives, and it drives field cost from counted per-vessel data
rather than assumed incidence rates.

Two reference documents carry the reasoning and must be updated alongside any change to the norms:

- `references/pv-certification-workload-model.md` — the engineering basis, group by group, and why
  ASME VIII Div 2 Part 5 is a per-vessel exception rather than a scope-wide standard
- `references/pv-certification-execution-plan.md` — the delivery sequencing the cost assumes

Things this model learned the hard way and that are easy to re-break:

- **Count the field population, don't estimate it.** The client register recorded 190 insulated
  vessels; a 35% incidence assumption had given ~140. That is ~฿250k of real cost.
- **Trigger-only tasks are trigger-only.** PTT's clarification of 21 Aug 2026 leaves calculation
  depth to the certifying engineer and does not mandate covering every nozzle. Running UG-37 on
  every opening of 994 vessels roughly doubles engineering hours for no statutory gain.
- **Carry a Group 1 verification escape rate.** Some document-complete vessels fail verification —
  typically a joint efficiency the MDR's NDT extent does not support under UW-12 — and drop into a
  reconstruction path in week six, when there is no slack.
- **Check PE capacity, not just PE cost.** 79% utilisation on a non-delegable statutory signature
  is why the named backup PE is a continuity control, not extra manpower.

## Testing

Each skill's package is internally named `scripts`, so run each suite as its own invocation — a
combined pytest session risks a module-name collision.

```bash
(cd qualitech-personal-opportunity-intelligence && python3 -m pytest tests/ -v)   # 12 tests
(cd qualitech-tender-control-tower && python3 -m pytest tests/ -v)                # 54 tests
```

Both suites must pass before any commit. New business logic ships with regressions that assert the
thing a reviewer would challenge first — population reconciliation, that a missing rate stays
`None`, that sell rates cannot leak into a cost build.

## Install

```bash
cp -r qualitech-personal-opportunity-intelligence ~/.claude/skills/
cp -r qualitech-tender-control-tower ~/.claude/skills/
```

## Known gaps

- The A0 service taxonomy (`references/service-taxonomy.md`) is still seed content. Any taxonomy
  fit judgment is `PROXY` until Qualitech's governed definitions replace it.
- NDT field-team day rates (IRIS, PAUT, ECT, RFT) are `None` in `rate_card.py`. The source workbook
  leaves them blank; the code refuses to fabricate them.
- `pv_certification_workload.py` internal-cost and contract-hire day rates are `ASSUMPTION` and
  need replacing with Qualitech's actual payroll loading.
- The TOR requirement extractor pulls six numeric patterns. Anything outside those six still needs
  a human read of the TOR.
