"""A3: Costing — traceable cost build-up. Runs independently of A4 (see a4_technical.py); neither
depends on the other's output. Every line item must be sourced; an assumption without a
documented note is rejected outright rather than silently priced.
"""
from __future__ import annotations


def build_cost(tender_case: dict, line_items: list[dict], overhead_pct: float = 0.0, margin_pct: float = 0.0) -> dict:
    """line_items: [{description, quantity, unit_rate, source, is_assumption, assumption_note}]"""
    if tender_case.get("bid_decision") not in ("GO", "CONDITIONAL_GO"):
        raise ValueError("A3 costing requires a confirmed GO or CONDITIONAL_GO bid_decision")

    priced_items = []
    subtotal = 0.0
    for item in line_items:
        if item.get("is_assumption") and not item.get("assumption_note"):
            raise ValueError(f"Line item {item.get('description')!r} is an assumption with no documented note")
        line_total = round(item["quantity"] * item["unit_rate"], 2)
        subtotal += line_total
        priced_items.append({**item, "line_total": line_total})

    overhead = round(subtotal * overhead_pct, 2)
    margin = round((subtotal + overhead) * margin_pct, 2)
    total_price = round(subtotal + overhead + margin, 2)

    return {
        "line_items": priced_items,
        "subtotal": round(subtotal, 2),
        "overhead_pct": overhead_pct,
        "overhead": overhead,
        "margin_pct": margin_pct,
        "margin": margin,
        "total_price": total_price,
        "tor_revision": tender_case["canonical_opportunity"].get("tor_revision"),
        "quantities_by_item": {item["description"]: item["quantity"] for item in line_items},
    }
