# A1–A7 Tender Control Tower Handoff (Governed Boundary)

**Integration status: LIVE.** `qualitech-tender-control-tower` is built and lives as a sibling
skill folder in this same repository (`../../qualitech-tender-control-tower/`). Its
`scripts/a1_intake.py::intake()` is the real receiving end of the handoff payload described
below — see that skill's `references/handoff-intake.md`, which must stay in lockstep with this
file. `A1_PREPARED` still only means the candidate pack exists locally, ready to hand off — it is
not itself the `Start A1` authorization (see "Explicit trigger required" below).

## What A0 may do

- Prepare an A1 candidate evidence pack in the background, **only** when
  `hard_gate_status == PASS` and `score_tier == HOT_PURSUE` (see `decision-contract.md`).
- Set `a1_action: A1_PREPARED` on that opportunity record.

## What A0 must never do

- Start A1 itself.
- Create or write a formal `bid_decision` (`GO` / `CONDITIONAL_GO` / `NO_GO`) — that field stays
  `null` until the governed Tender Control Tower sets it.
- Register for a tender, contact a buyer/partner/customer, submit a bid, or send any external
  message.
- Relabel its own `effective_recommendation` as a GO/NO-GO decision when handing off — the
  Tender Control Tower's A1 intake and A6 independent QA remain the sole owners of that decision.

## Explicit trigger required

The transition from A0 to A1 happens **only** when the user gives the literal instruction
`Start A1` for a specific opportunity. `human_start_a1_authorization_guard` blocks the handoff
adapter from firing on anything else — a high score, a `PASS` gate, or an `A1_PREPARED` pack
existing are not themselves authorization.

## Handoff payload (what `a1a7_handoff_adapter` transfers to the Tower's A1 intake once authorized)

Must match the Tower's `references/handoff-intake.md` `REQUIRED_PAYLOAD_FIELDS` exactly — if one
side changes its field names, update the other in the same change:

- `canonical_opportunity` — the normalized record (from `normalize_opportunity.py`)
- `source_documents` — all source documents and their provenance
- `evidence_ledger` — full evidence ledger, including `TBC`/`ASSUMPTION`/`PROXY` items, not just
  confirmed facts
- `open_evidence_gaps` — explicit list, not implied by absence
- `deadline_calculation` — the full traceable result from `business_hours.calculate()`, not just a
  bare deadline string
- `gate_snapshot` — `hard_gate_status` plus per-gate detail, including each gate's supporting
  evidence's validity window (the Tower's A6 "no false PASS" check re-verifies this at QA time)
- `score_snapshot` — `score_tier` and factor trace at handoff
- `source_trace` — where every fact in the record came from

A1 intake on the Tower side rejects (`intake_status: INCOMPLETE`) any payload missing one of these
fields rather than proceeding on a guess — so an incomplete handoff surfaces immediately as a
blocked A1, not a silent gap discovered later at A6.

## A6 independent QA preservation

`a6_independent_qa_consistency_guard` must never be weakened by this skill. If the real Tender
Control Tower's A6 stage finds a contradiction (quantities, revisions, deadlines, exclusions,
certificate claims, pricing assumptions, false `PASS` indicators), that issue returns to the
owning stage — this skill does not silently resolve it on the Tower's behalf.
