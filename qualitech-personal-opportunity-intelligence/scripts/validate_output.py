"""Capability 26 (partial) + output-contract enforcement: rejects any rendered output that skips
a required field, uses vocabulary outside the decision contract, or violates the A1/bid_decision
invariants. Run this on every rendered output before it reaches the user.
"""
from __future__ import annotations

from scripts.normalize_opportunity import EFFECTIVE_RECOMMENDATIONS, A1_ACTIONS, BID_DECISIONS

REQUIRED_KEYS_BY_TYPE = {
    "Critical Now": ["what_is_it", "why_fit", "evidence", "missing", "effective_recommendation", "next_action"],
    "Morning Brief": ["lead", "items"],
    "Weekly Watchlist": ["live_opportunities", "market_signals"],
    "Opportunity 360": [
        "what_is_it", "why_fit", "confirmed_facts", "system_inference", "proxy_facts",
        "missing_sources", "open_evidence_gaps", "gates", "score_trace",
        "effective_recommendation", "next_action", "audit_links",
    ],
    "A1 Candidate Pack": [
        "what_is_it", "why_fit", "evidence", "missing", "effective_recommendation",
        "next_action", "a1_action", "bid_decision", "handoff_payload",
    ],
    "Source Health Note": ["coverage", "failed_or_unconnected_sources", "note"],
    "Learning Confirmation": ["user_feedback", "proposed_rule", "guardrail_note"],
}

# Within the outputs that carry the six-question narrative, these must be non-empty, not just present.
_NON_EMPTY_KEYS = {"what_is_it", "why_fit", "effective_recommendation", "next_action"}


def validate(output: dict) -> list[str]:
    errors: list[str] = []
    output_type = output.get("output_type")

    if output_type not in REQUIRED_KEYS_BY_TYPE:
        return [f"Unknown output_type {output_type!r} — not in the governed output contract"]

    for key in REQUIRED_KEYS_BY_TYPE[output_type]:
        if key not in output:
            errors.append(f"{output_type}: missing required field '{key}'")
        elif key in _NON_EMPTY_KEYS and output[key] in (None, ""):
            errors.append(f"{output_type}: required field '{key}' is empty")

    if "effective_recommendation" in output and output["effective_recommendation"] not in EFFECTIVE_RECOMMENDATIONS:
        errors.append(f"{output_type}: invalid effective_recommendation {output['effective_recommendation']!r}")

    if "a1_action" in output and output["a1_action"] not in A1_ACTIONS:
        errors.append(f"{output_type}: invalid a1_action {output['a1_action']!r}")

    if "bid_decision" in output and output["bid_decision"] not in BID_DECISIONS:
        errors.append(f"{output_type}: invalid bid_decision {output['bid_decision']!r}")

    if output_type == "A1 Candidate Pack":
        if output.get("a1_action") != "A1_PREPARED":
            errors.append("A1 Candidate Pack rendered without a1_action == 'A1_PREPARED'")
        if output.get("bid_decision") is not None:
            errors.append("A1 Candidate Pack must have bid_decision == null at A0")

    return errors
