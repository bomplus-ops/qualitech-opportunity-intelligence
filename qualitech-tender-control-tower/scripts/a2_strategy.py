"""A2: Strategy. recommend_go_no_go() is a deterministic recommendation only.
confirm_bid_decision() is the ONLY function in this skill allowed to write tender_case['bid_decision'],
and it requires the value to come from an explicit human confirmation — never from
recommend_go_no_go()'s return value being piped straight through.
"""
from __future__ import annotations

VALID_DECISIONS = {"GO", "CONDITIONAL_GO", "NO_GO"}


def recommend_go_no_go(tender_case: dict, strategic_inputs: dict) -> str:
    if tender_case["intake_status"] != "COMPLETE":
        raise ValueError("Cannot run A2 strategy on an INCOMPLETE intake")

    gate_status = tender_case["gate_snapshot"].get("hard_gate_status")
    score_tier = tender_case["score_snapshot"].get("score_tier")

    if gate_status == "BLOCKED":
        return "NO_GO"
    if gate_status == "HOLD":
        return "CONDITIONAL_GO"

    capacity_available = strategic_inputs.get("capacity_available", True)
    competition_level = strategic_inputs.get("competition_level", "unknown")  # low/medium/high/unknown

    if not capacity_available:
        return "CONDITIONAL_GO"
    if score_tier == "HOT_PURSUE" and competition_level in ("low", "medium"):
        return "GO"
    if score_tier in ("HOT_PURSUE", "REVIEW"):
        return "CONDITIONAL_GO"
    return "NO_GO"


def confirm_bid_decision(tender_case: dict, human_confirmed_decision: str, conditions: list[str] | None = None) -> dict:
    if human_confirmed_decision not in VALID_DECISIONS:
        raise ValueError(f"Invalid bid decision: {human_confirmed_decision!r}")

    updated = dict(tender_case)
    updated["bid_decision"] = human_confirmed_decision
    if human_confirmed_decision == "CONDITIONAL_GO":
        updated["conditions"] = [{"description": c, "status": "OPEN"} for c in (conditions or [])]
    else:
        updated["conditions"] = []
    return updated
