---
name: qualitech-tender-control-tower
description: Governed A1-A7 tender pipeline for Qualitech PLC — Intake, Strategy, Costing/Technical (parallel), Commercial, Independent QA, and Submission Readiness. Runs only after the user gives the literal instruction "Start A1" for a specific opportunity handed off from qualitech-personal-opportunity-intelligence (A0). Use for building a costed, technically-compliant, independently-QA'd tender package for a specific opportunity — never for opportunity discovery/screening (that's A0's job) and never to perform the actual submission.
---

# Qualitech Tender Control Tower (A1–A7)

The governed downstream process that `qualitech-personal-opportunity-intelligence` (A0) hands off
to. A0 screens and prioritizes; this skill turns one specific, human-authorized opportunity into a
costed, technically compliant, independently QA'd, submission-ready package.

**This skill never decides to bid, and never submits anything.** It runs the *process*; a human
makes the *call* and performs the *submission*. See
`references/decision-contract.md` for the exact boundary and
`references/submission-readiness.md` for why A7 stops at "ready," not "sent."

## Entry condition

Only start this pipeline when the user has given the literal instruction **`Start A1`** for a
specific opportunity. A0's `A1_PREPARED` state on an opportunity is not itself authorization —
it means a candidate pack exists, ready to hand off. Enforcing the `Start A1` instruction is the
calling context's responsibility (see `references/handoff-intake.md`).

## Stage sequence

```
A1 Intake -> A2 Strategy -> A3 Costing + A4 Technical (parallel) -> A5 Commercial
          -> A6 Independent QA -> A7 Submission Readiness
```

Full input/output/gate spec for each stage: `references/stage-contract.md`.

1. **A1 — `scripts/a1_intake.py::intake()`**. Validates the A0 handoff payload against
   `references/handoff-intake.md`. Produces `intake_status: COMPLETE | INCOMPLETE`. An incomplete
   handoff halts here — it is never patched with an invented value.
2. **A2 — `scripts/a2_strategy.py`**. `recommend_go_no_go()` computes a deterministic
   recommendation from A0's gate/score snapshot plus supplied strategic inputs. That
   recommendation is *not* the formal decision. `confirm_bid_decision()` is the only function
   permitted to write `tender_case['bid_decision']`, and it must be called with a value the human
   actually confirmed (which may match or override the recommendation) — never auto-piped through.
   `NO_GO` halts the pipeline permanently for this opportunity.
3. **A3 — `scripts/a3_costing.py::build_cost()`** and **A4 —
   `scripts/a4_technical.py::build_compliance_matrix()`**. Independent of each other — neither
   reads the other's output, and running them in either order produces the same result each.
   When pricing a line item, check `scripts/rate_card.py` first — it holds real, sourced rates
   (Qualitech's LAB price list, a filled-in labor rate card, standard overhead/margin/VAT
   percentages) per `references/rate-card.md`. `lookup_lab_price()` / `lookup_labor_rate()`
   return `None` for anything not yet sourced (notably NDT field-team day rates — the source
   workbook leaves those blank) — treat `None` as "no rate available," never substitute 0 or
   another role's rate. When extracting requirements from a real TOR document for A4's matrix,
   `scripts/tor_requirement_extractor.py::extract_all()` pulls the six numeric patterns documented
   in `references/tor-requirement-patterns.md` (registered capital, experience thresholds, bid
   validity, performance bond %, penalty rate, warranty days) — verified against an actual PTT
   TOR, including that TOR's real PDF text-extraction quirks. A3
   rejects any pricing assumption without a documented note. A4 never marks a requirement
   `COMPLIANT` without `CONFIRMED` evidence behind it.

   For a **pressure-vessel certification scope** — a population of existing vessels that a
   วุฒิวิศวกร has to certify — build A3's cost from `scripts/pv_certification_workload.py`
   rather than a per-vessel lump sum. It decomposes the work into ten ASME/API tasks (ASME VIII
   Div 1 UG-27/UG-32/UG-36..42, ASME IX QW-201/QW-301/QW-484, ASME II-D, API 510 §5/§7/§8,
   API 574) with per-vessel norms that scale with how much documentation survives, and it drives
   field cost from counted per-vessel data rather than assumed incidence rates. See
   `references/pv-certification-workload-model.md` for the engineering basis and
   `references/pv-certification-execution-plan.md` for the delivery sequencing that cost assumes.
   Two rules the module enforces and A3 must not bypass: sell rates from `rate_card.py` are never
   valid cost inputs (use `role_hourly_rate(role, "blended_cost")`), and any quantity that depends
   on an unanswered client question is reported as a band, never collapsed to a point estimate.
4. **A5 — `scripts/a5_commercial.py::build_commercial_package()`**. Requires both A3 and A4
   complete; merges them into pricing/terms/exclusions.
5. **A6 — `scripts/a6_qa_guard.py::run_qa()`**. Runs the seven checks in
   `references/a6-qa-checklist.md` (quantity, revision, deadline, exclusion, certificate-claim,
   pricing-assumption, and false-PASS consistency). Only reports findings tagged with the owning
   stage — never edits another stage's output itself.
6. **A7 — `scripts/a7_submission.py::assess_readiness()`**. `READY` only when the bid decision is
   confirmed (and, for `CONDITIONAL_GO`, every condition is `RESOLVED`) and A6 has zero open
   findings. Always returns `submitted: False` — there is no code path in this skill that performs
   an actual submission.

`scripts/pipeline.py` is a thin wrapper calling these in order — no business logic of its own, just
the wiring described above.

## Autonomy boundary

May do autonomously: validate intake, compute a strategy *recommendation*, build costing/technical
drafts once a human-confirmed `GO`/`CONDITIONAL_GO` exists, assemble the commercial package,
run independent QA, assess submission readiness.

Must never do autonomously: write `bid_decision` from its own inference, mark a `CONDITIONAL_GO`
condition `RESOLVED` on its own judgment, silently fix an A6 finding, or perform the actual
submission (upload, portal registration, buyer contact, email) — those stay human actions outside
this skill's code paths entirely, same boundary A0 holds for external delivery.

## Testing note

Run `python3 -m pytest tests/test_regressions.py -v` **from within this skill's own directory**.
This package's internal modules and the sibling `qualitech-personal-opportunity-intelligence`
skill both use a top-level package literally named `scripts` — running both test suites in one
combined pytest session risks a module-name collision. Test each skill independently; that also
matches how they're installed (each copied separately into `~/.claude/skills/<name>/`).
