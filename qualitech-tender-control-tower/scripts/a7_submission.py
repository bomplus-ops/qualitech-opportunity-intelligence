"""A7: Submission readiness. Produces a certificate only — never submits anything. There is no
network call, HTTP client, or email path anywhere in this module (see tests/test_regressions.py's
network-import check, same pattern as A0's).
"""
from __future__ import annotations


def assess_readiness(tender_case: dict) -> dict:
    reasons = []

    bid_decision = tender_case.get("bid_decision")
    conditions = tender_case.get("conditions", [])
    conditions_resolved = all(c["status"] == "RESOLVED" for c in conditions)

    bid_ok = bid_decision in ("GO", "CONDITIONAL_GO")
    if not bid_ok:
        reasons.append(f"bid_decision is {bid_decision!r}, not GO/CONDITIONAL_GO")
    elif bid_decision == "CONDITIONAL_GO" and not conditions_resolved:
        open_count = sum(1 for c in conditions if c["status"] != "RESOLVED")
        reasons.append(f"CONDITIONAL_GO has {open_count} unresolved condition(s)")
    bid_decision_confirmed = bid_ok and (bid_decision != "CONDITIONAL_GO" or conditions_resolved)

    blocking_findings = [f for f in tender_case.get("qa_findings", []) if f["severity"] == "BLOCKING"]
    a6_clean = len(blocking_findings) == 0
    if blocking_findings:
        reasons.append(f"{len(blocking_findings)} open A6 BLOCKING finding(s)")

    checklist = {"bid_decision_confirmed": bid_decision_confirmed, "a6_clean": a6_clean}
    readiness = "READY" if all(checklist.values()) else "NOT_READY"

    return {
        "submission_readiness": readiness,
        "checklist": checklist,
        "blocking_reasons": reasons,
        "submitted": False,  # never set true by this skill — no code path exists to do so
        "sign_off": None,  # blank; filled in by a human outside this skill
    }
