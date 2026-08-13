# Stage Contract (A1–A7)

Governed sequence:

```
A1 Intake -> A2 Strategy -> A3 Costing + A4 Technical (parallel) -> A5 Commercial
          -> A6 Independent QA -> A7 Submission (readiness only, never the act of submitting)
```

Each stage below states its required inputs, what it produces, and the gate that must pass before
the next stage may run. A stage that doesn't meet its gate blocks — it does not proceed with a
partial result relabeled as complete.

## A1 — Intake

**Input**: the handoff payload from `qualitech-personal-opportunity-intelligence` (A0), per
`references/handoff-intake.md`.
**Output**: a `tender_case` record with `intake_status: COMPLETE | INCOMPLETE` and, if incomplete,
the exact list of missing required fields.
**Gate to A2**: `intake_status == COMPLETE`. An incomplete intake halts the pipeline at A1 — it
never proceeds into strategy on a partial record.

## A2 — Strategy

**Input**: the `tender_case` from A1, plus strategic inputs (competition assessment, capacity
outlook, relationship value — supplied by the user, not invented by this skill).
**Output**: a `recommended_decision` (`GO | CONDITIONAL_GO | NO_GO`) computed deterministically
from the A0 gate/score snapshot plus the strategic inputs. This is a **recommendation only**.
**Gate to A3/A4**: `bid_decision` must be **explicitly confirmed by a human** before it is written
to the case and before A3/A4 may start. The system never writes its own recommendation into
`bid_decision` — see `references/decision-contract.md`. `NO_GO` halts the pipeline permanently for
this opportunity; nothing downstream runs.

## A3 — Costing (parallel with A4)

**Input**: confirmed `bid_decision` in `{GO, CONDITIONAL_GO}`, the canonical opportunity's scope,
and line-item cost inputs (labor rates/hours, equipment, materials, subcontractor, overhead %,
margin %).
**Output**: a traceable cost build-up (input → formula → result → source, same discipline as A0's
capacity/reliability calculator) and a total price.
**Gate to A5**: cost build-up complete with every line item sourced (no invented rate/quantity).

## A4 — Technical (parallel with A3)

**Input**: confirmed `bid_decision`, the TOR requirements list, and the evidence ledger handed off
from A0.
**Output**: a requirement-by-requirement compliance matrix: `COMPLIANT | PARTIAL | EXCEPTION`,
each row citing the evidence item backing it. A requirement with no `CONFIRMED` evidence is never
marked `COMPLIANT` — it's `PARTIAL` or `EXCEPTION` with the gap stated.
**Gate to A5**: every mandatory requirement has a row in the matrix; no silent omissions.

A3 and A4 do not depend on each other's output — order between them must not affect either
result (see `test_11_parallel_costing_and_technical_are_order_independent`).

## A5 — Commercial

**Input**: completed A3 output and completed A4 output.
**Output**: a commercial package — pricing schedule, terms, exclusions (merged from A3+A4,
consistent with both), validity period.
**Gate to A6**: A3 and A4 both complete; commercial package's exclusions and quantities trace back
to specific A3/A4 line items (not restated from memory).

## A6 — Independent QA

**Input**: the full case (A1 intake, A2 decision, A3 costing, A4 technical, A5 commercial).
**Output**: a list of findings, each tagged with the stage that owns the fix
(`references/a6-qa-checklist.md` defines the specific checks). A6 never edits A3/A4/A5 output
itself — it returns findings to the owning stage.
**Gate to A7**: zero unresolved findings. Any finding present blocks A7 regardless of how minor it
looks — resolution means the owning stage re-runs and A6 re-checks, not a manual override here.

## A7 — Submission Readiness

**Input**: a clean A6 pass, confirmed `bid_decision`, and — if `bid_decision == CONDITIONAL_GO` —
evidence that every stated condition has been resolved.
**Output**: a submission-readiness certificate with a blank human sign-off box, same discipline as
A0's `system-health-certificate`: defaults to **NOT READY**, only reads READY when every gate
above is satisfied with cited evidence.
**Hard boundary**: A7 prepares the package. It never performs the actual submission (upload,
portal registration, buyer contact, email) — that is always a separate, explicitly authorized
human action outside this skill. See `references/submission-readiness.md`.
