"""Capabilities 16-21 + 25 (composers): builds the seven governed outputs from
references/output-contract.md. Every renderer here does two things only — format data that was
already decided elsewhere, and answer the six required questions. None of these functions send,
submit, publish, or otherwise perform an external-delivery action (see capability 26 / test 10 —
this module has no network calls, no email, no HTTP client, by construction).
"""
from __future__ import annotations

from scripts.normalize_opportunity import is_low_value_noise  # noqa: F401 (re-exported for callers)

_PRIORITY_ORDER = {"BLOCKED": 0, "HOLD": 1, "HOT_PURSUE": 2, "REVIEW": 3, "WATCH": 4, "ARCHIVE": 5}
_ACTIONABLE_RECOMMENDATIONS = {"HOT_PURSUE", "REVIEW", "HOLD", "BLOCKED"}


def _base_answers(opportunity: dict) -> dict:
    return {
        "what_is_it": f"{opportunity.get('title', '(untitled)')} — {opportunity.get('client', '(unknown client)')}",
        "why_fit": opportunity.get("taxonomy_reason", "Taxonomy fit not yet classified."),
        "evidence": opportunity.get("evidence_summary", []),
        "missing": list(opportunity.get("missing_required_fields", [])) + list(opportunity.get("open_evidence_gaps", [])),
        "effective_recommendation": opportunity["effective_recommendation"],
        "next_action": opportunity.get("next_action", "No action required"),
    }


def render_critical_now(opportunity: dict) -> dict:
    return {
        "output_type": "Critical Now",
        **_base_answers(opportunity),
        "deadline": opportunity.get("deadline"),
        "one_tap_decision_path": opportunity.get("one_tap_decision_path"),
    }


def _priority_key(o: dict) -> tuple:
    return (_PRIORITY_ORDER.get(o["effective_recommendation"], 9), o.get("deadline") or "")


def render_morning_brief(opportunities: list[dict], changes_since_prior: list[dict] | None = None) -> dict:
    changes_since_prior = changes_since_prior or []
    visible = [o for o in opportunities if not o.get("is_low_value_noise")]
    suppressed_count = len(opportunities) - len(visible)
    ordered = sorted(visible, key=_priority_key)
    actionable = [
        o for o in ordered
        if o["effective_recommendation"] in _ACTIONABLE_RECOMMENDATIONS
        and o.get("next_action") not in (None, "No action required")
    ]
    lead = "No action required" if not actionable else f"{len(actionable)} item(s) need attention"
    return {
        "output_type": "Morning Brief",
        "lead": lead,
        "changes_since_prior_run": changes_since_prior,
        "items": [_base_answers(o) for o in ordered],
        "suppressed_low_value_count": suppressed_count,
    }


def render_weekly_watchlist(live_opportunities: list[dict], market_signals: list[dict]) -> dict:
    visible = [o for o in live_opportunities if not o.get("is_low_value_noise")]
    return {
        "output_type": "Weekly Watchlist",
        "live_opportunities": [_base_answers(o) for o in visible],
        "market_signals": market_signals,
        "suppressed_low_value_count": len(live_opportunities) - len(visible),
    }


def render_opportunity_360(opportunity: dict) -> dict:
    answers = _base_answers(opportunity)
    return {
        "output_type": "Opportunity 360",
        "what_is_it": answers["what_is_it"],
        "why_fit": answers["why_fit"],
        "confirmed_facts": opportunity.get("confirmed_facts", []),
        "system_inference": opportunity.get("system_inference", []),
        "proxy_facts": opportunity.get("proxy_facts", []),
        "missing_sources": opportunity.get("missing_sources", []),
        "open_evidence_gaps": opportunity.get("open_evidence_gaps", []),
        "gates": opportunity.get("gates", {}),
        "score_trace": opportunity.get("score_trace", {}),
        "effective_recommendation": opportunity["effective_recommendation"],
        "next_action": opportunity.get("next_action"),
        "audit_links": opportunity.get("audit_links", []),
    }


def render_a1_candidate_pack(opportunity: dict) -> dict:
    if opportunity.get("a1_action") != "A1_PREPARED":
        raise ValueError("A1 Candidate Pack may only be rendered when a1_action == 'A1_PREPARED'")
    if opportunity.get("bid_decision") is not None:
        raise ValueError("bid_decision must remain null at A0 — found a non-null value")
    return {
        "output_type": "A1 Candidate Pack",
        **_base_answers(opportunity),
        "a1_action": "A1_PREPARED",
        "bid_decision": None,
        "handoff_payload": opportunity.get("handoff_payload", {}),
    }


def render_source_health_note(source_rows: list[dict]) -> dict:
    due = [r for r in source_rows if r["current_health"] != "NOT_DUE"]
    parsed = [r for r in due if r["current_health"] == "PARSED"]
    coverage = "FULL" if due and len(parsed) == len(due) else "PARTIAL"
    failed_or_unconnected = [r for r in source_rows if r["current_health"] in {"FAILED", "NOT_CONNECTED", "PARTIAL"}]
    note = (
        "All due sources parsed successfully."
        if coverage == "FULL"
        else "Coverage is PARTIAL — one or more due sources failed, were not connected, or "
             "returned partial results. This does not mean no opportunities exist."
    )
    return {
        "output_type": "Source Health Note",
        "coverage": coverage,
        "failed_or_unconnected_sources": failed_or_unconnected,
        "note": note,
    }


def render_learning_confirmation(feedback_record: dict, proposed_rule: dict) -> dict:
    return {
        "output_type": "Learning Confirmation",
        "user_feedback": feedback_record,
        "proposed_rule": proposed_rule,
        "guardrail_note": "Rule generalized from the stated work method/scope evidence, not from "
                           "a single keyword or phrase; does not override decision-contract "
                           "precedence.",
    }
