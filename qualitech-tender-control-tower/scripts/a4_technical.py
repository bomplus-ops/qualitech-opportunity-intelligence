"""A4: Technical — requirement-by-requirement compliance matrix against A0's evidence ledger.
Runs independently of A3 (see a3_costing.py). A requirement is never marked COMPLIANT without a
CONFIRMED evidence match — no benefit of the doubt.
"""
from __future__ import annotations


def build_compliance_matrix(tender_case: dict, requirements: list[dict]) -> dict:
    """requirements: [{requirement_id, description, mandatory, quantity, matched_evidence_id, exclusion_note}]"""
    if tender_case.get("bid_decision") not in ("GO", "CONDITIONAL_GO"):
        raise ValueError("A4 technical requires a confirmed GO or CONDITIONAL_GO bid_decision")

    evidence_by_id = {e["evidence_id"]: e for e in tender_case.get("evidence_ledger", [])}
    rows = []
    for req in requirements:
        evidence = evidence_by_id.get(req.get("matched_evidence_id"))
        if evidence and evidence.get("label") == "CONFIRMED":
            status, exclusion_note = "COMPLIANT", None
        elif req.get("exclusion_note"):
            status, exclusion_note = "EXCEPTION", req["exclusion_note"]
        else:
            status, exclusion_note = "PARTIAL", None

        rows.append({
            "requirement_id": req["requirement_id"],
            "description": req["description"],
            "mandatory": req.get("mandatory", True),
            "quantity": req.get("quantity"),
            "status": status,
            "evidence_id": req.get("matched_evidence_id"),
            "exclusion_note": exclusion_note,
        })

    return {
        "rows": rows,
        "tor_revision": tender_case["canonical_opportunity"].get("tor_revision"),
        "quantities_by_requirement": {r["requirement_id"]: r["quantity"] for r in rows if r["quantity"] is not None},
        "exclusions": [r["exclusion_note"] for r in rows if r["status"] == "EXCEPTION"],
    }
