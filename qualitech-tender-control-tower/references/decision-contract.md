# Decision Contract (Tower, A1–A7)

Extends the A0 vocabulary (`qualitech-personal-opportunity-intelligence/references/decision-contract.md`)
with the fields this Tower owns.

| Field | Allowed values | Who may set it |
|---|---|---|
| `intake_status` | `COMPLETE`, `INCOMPLETE` | A1, deterministically |
| `recommended_decision` | `GO`, `CONDITIONAL_GO`, `NO_GO` | A2, deterministically — a recommendation only |
| `bid_decision` | `null`, `GO`, `CONDITIONAL_GO`, `NO_GO` | **Human only**, via explicit confirmation of (or override of) the A2 recommendation |
| `condition_status` (when `bid_decision == CONDITIONAL_GO`) | `OPEN`, `RESOLVED` per condition | Human confirms resolution; the system tracks state, never marks a condition resolved on its own inference |
| `qa_finding.severity` | `BLOCKING`, `ADVISORY` | A6, deterministically |
| `qa_finding.owning_stage` | `A2`, `A3`, `A4`, `A5` | A6, deterministically |
| `submission_readiness` | `READY`, `NOT_READY` | A7, deterministically |
| `submitted` | always `false` inside this skill | Never set true here — submission is an external human action this skill has no path to perform |

## The one rule that matters most

**`bid_decision` is never written by this skill's own inference.** A2 computes a
`recommended_decision` from deterministic inputs (A0's gate/score snapshot plus supplied
strategic factors) and stops there. The case's actual `bid_decision` field stays `null` until a
human explicitly confirms — confirming the recommendation as-is, or overriding it — and only that
confirmed value may ever be written to `bid_decision`. This mirrors A0's own boundary ("must not
autonomously... make the formal bid decision") and extends it through the entire Tower: the Tower
runs the *process*, a human makes the *call*.

## NO_GO is permanent for this opportunity

Once `bid_decision == NO_GO`, no stage past A2 runs. Re-opening requires a new intake from A0 (a
`REOPENED` change event on the source opportunity, or explicit human instruction to restart) —
never a silent re-entry into A3 on an opportunity already marked `NO_GO`.

## A6 findings are never self-resolved

A `BLOCKING` finding from A6 can only be cleared by the owning stage producing a corrected output
that A6 re-checks and passes. A6 itself has no "override" or "accept anyway" action — that keeps
the independent-review property intact (see `references/a6-qa-checklist.md`).
