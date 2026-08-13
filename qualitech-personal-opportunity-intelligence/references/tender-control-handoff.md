# A1–A7 Tender Control Tower Handoff (Governed Boundary)

**Integration status: PENDING.** This skill's brief requires integrating with an existing
`qualitech-tender-control-tower` skill/system for the governed A1–A7 workflow. As of this build,
no such repo or skill was found attached to this session — `a1a7_handoff_adapter` below is
therefore a **stub** that defines the handoff contract but has no live system to call. Do not
treat `A1_PREPARED` as having actually started A1 anywhere; it means the candidate pack exists
locally, ready to hand off once the real integration point is confirmed.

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

## Handoff payload (what `a1a7_handoff_adapter` transfers once authorized and once the real
integration point exists)

- Canonical opportunity record (from `normalize_opportunity.py`)
- All source documents and their provenance
- Full evidence ledger (including `TBC`/`ASSUMPTION`/`PROXY` items — not just confirmed facts)
- Open evidence gaps
- Deadline and effective-business-hours calculation
- Full source trace

## A6 independent QA preservation

`a6_independent_qa_consistency_guard` must never be weakened by this skill. If the real Tender
Control Tower's A6 stage finds a contradiction (quantities, revisions, deadlines, exclusions,
certificate claims, pricing assumptions, false `PASS` indicators), that issue returns to the
owning stage — this skill does not silently resolve it on the Tower's behalf.
