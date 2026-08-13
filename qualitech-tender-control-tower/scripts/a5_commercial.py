"""A5: Commercial — merges completed A3 + A4 into a pricing/terms package. Requires both inputs;
never assembles a partial package from just one side.
"""
from __future__ import annotations


def build_commercial_package(
    tender_case: dict,
    costing: dict,
    technical: dict,
    deadline: str | None = None,
    exclusions: list[str] | None = None,
    certificate_claims: list[dict] | None = None,
) -> dict:
    if costing is None or technical is None:
        raise ValueError("A5 requires both A3 costing and A4 technical outputs")

    merged_exclusions = list(dict.fromkeys((exclusions or []) + technical.get("exclusions", [])))

    return {
        "total_price": costing["total_price"],
        "tor_revision": costing.get("tor_revision"),
        "technical_tor_revision": technical.get("tor_revision"),
        "deadline": deadline,
        "exclusions": merged_exclusions,
        "certificate_claims": certificate_claims or [],
        "validity_period_days": tender_case.get("validity_period_days", 90),
    }
