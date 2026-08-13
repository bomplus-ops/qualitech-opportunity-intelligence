# A0 → A1 Handoff Intake Contract

This must stay in lockstep with
`qualitech-personal-opportunity-intelligence/references/tender-control-handoff.md` — that file
defines what A0 sends; this file defines what A1 requires to accept it. If one changes, check the
other.

## Required payload fields (from A0's `a1a7_handoff_adapter`)

- `canonical_opportunity` — the normalized record (client, title, reference, scope, requirements,
  submission method, geography, TOR revision)
- `source_documents` — with provenance (source, retrieval time, revision, hash where available)
- `evidence_ledger` — full ledger including `TBC`/`ASSUMPTION`/`PROXY` items, not just confirmed
  facts
- `open_evidence_gaps` — explicit list, not implied by absence
- `deadline_calculation` — the full traceable business-hours result from A0's
  `business_hours.calculate()`, not just a bare deadline string
- `gate_snapshot` — A0's `hard_gate_status` and per-gate detail at the moment of handoff, each
  gate's supporting evidence `as_of` timestamp (needed by A6 check 7, "no false PASS")
- `score_snapshot` — A0's `score_tier` and factor trace at handoff
- `source_trace` — where every fact in the record came from

## A1's job

Validate every field above is present and non-empty. Anything missing goes into
`missing_required_fields` on the resulting `tender_case`, and `intake_status` is `INCOMPLETE`.
A1 never fabricates a missing field to let intake "succeed" — an incomplete handoff is a real
blocker, and the Tower says so rather than proceeding on a guess.

## Authorization boundary preserved

Receiving an `A1_PREPARED` pack from A0 is not itself authorization to run A1. Per A0's own
boundary, A1 only begins on the user's literal `Start A1` instruction. This Tower's `a1_intake.py`
assumes that authorization has already been given by the time it's called — enforcing the
instruction-level gate is the calling context's job, same as it is for A0's
`human_start_a1_authorization_guard`.
