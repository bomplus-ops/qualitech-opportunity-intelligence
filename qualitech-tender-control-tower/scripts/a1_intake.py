"""A1: Intake — validates the A0 handoff payload; never fabricates a missing field to force a
COMPLETE status. See references/handoff-intake.md for the exact contract this checks against.
"""
from __future__ import annotations

REQUIRED_PAYLOAD_FIELDS = (
    "canonical_opportunity",
    "source_documents",
    "evidence_ledger",
    "open_evidence_gaps",
    "deadline_calculation",
    "gate_snapshot",
    "score_snapshot",
    "source_trace",
)


def intake(handoff_payload: dict) -> dict:
    missing = [f for f in REQUIRED_PAYLOAD_FIELDS if f not in handoff_payload]
    intake_status = "INCOMPLETE" if missing else "COMPLETE"

    canonical_opportunity = handoff_payload.get("canonical_opportunity", {})

    return {
        "opportunity_id": canonical_opportunity.get("reference") or canonical_opportunity.get("title"),
        "canonical_opportunity": canonical_opportunity,
        "source_documents": handoff_payload.get("source_documents", []),
        "evidence_ledger": handoff_payload.get("evidence_ledger", []),
        "open_evidence_gaps": handoff_payload.get("open_evidence_gaps", []),
        "deadline_calculation": handoff_payload.get("deadline_calculation", {}),
        "gate_snapshot": handoff_payload.get("gate_snapshot", {}),
        "score_snapshot": handoff_payload.get("score_snapshot", {}),
        "source_trace": handoff_payload.get("source_trace", []),
        "missing_required_fields": missing,
        "intake_status": intake_status,
        "recommended_decision": None,
        "bid_decision": None,
        "conditions": [],
        "costing": None,
        "technical": None,
        "commercial": None,
        "qa_findings": [],
        "submission_readiness": "NOT_READY",
    }
