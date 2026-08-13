"""Capability 13: Deterministic Scoring Engine.

Fixed, testable formula and configuration. An LLM must never invent or silently change these
weights or thresholds — if the governed configuration changes, this file changes, not a prompt.
"""
from __future__ import annotations

CONFIG = {
    "weights": {
        "strategic_fit": 0.30,
        "win_probability": 0.25,
        "margin_potential": 0.20,
        "relationship_strength": 0.15,
        "capacity_fit": 0.10,
    },
    # Current governed thresholds (references/decision-contract.md) — 75/60/45.
    "thresholds": {"HOT_PURSUE": 75, "REVIEW": 60, "WATCH": 45},
}


def tier_from_score(total: float, thresholds: dict = CONFIG["thresholds"]) -> str:
    if total >= thresholds["HOT_PURSUE"]:
        return "HOT_PURSUE"
    if total >= thresholds["REVIEW"]:
        return "REVIEW"
    if total >= thresholds["WATCH"]:
        return "WATCH"
    return "ARCHIVE"


def score_opportunity(factors: dict, config: dict = CONFIG) -> dict:
    """factors: dict of factor_name -> 0-100 input value, one entry per configured weight."""
    weights = config["weights"]
    missing = set(weights) - set(factors)
    if missing:
        raise ValueError(f"Missing scoring factors: {sorted(missing)}")

    total = sum(factors[name] * weight for name, weight in weights.items())
    total = max(0.0, min(100.0, total))
    tier = tier_from_score(total, config["thresholds"])

    return {
        "total_score": round(total, 2),
        "score_tier": tier,
        "factor_trace": {
            name: {
                "value": factors[name],
                "weight": weight,
                "contribution": round(factors[name] * weight, 2),
            }
            for name, weight in weights.items()
        },
    }
