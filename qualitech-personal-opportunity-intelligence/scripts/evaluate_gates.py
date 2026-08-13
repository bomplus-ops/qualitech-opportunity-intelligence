"""Capability 12 (Hard-Gate Evaluator) + Capability 14 (Gate-Override Recommendation Resolver).

Evaluates the five governed gates plus the taxonomy pre-check, then resolves the effective
recommendation and a1_action per the decision precedence in references/decision-contract.md.
A high score never overrides a non-PASS gate — see resolve_effective_recommendation below.
"""
from __future__ import annotations

from scripts.normalize_opportunity import EFFECTIVE_RECOMMENDATIONS, A1_ACTIONS  # noqa: F401 (re-exported for callers)

GATE_NAMES = (
    "qualification_evidence",
    "deadline",
    "partner_oem",
    "mobilization_resources",
    "geography_logistics",
)


def evaluate_qualification_evidence_gate(evidence_items: list[dict]) -> tuple[str, list[str]]:
    """Each item: {requirement_id, mandatory, required_scope, evidence_scope, label, expired,
    confirmed_non_compliance}. required_scope/evidence_scope in {"company", "personnel"}.
    """
    blocked, hold = [], []
    for item in evidence_items:
        if not item.get("mandatory"):
            continue
        rid = item.get("requirement_id", "<unnamed requirement>")

        if item.get("confirmed_non_compliance"):
            blocked.append(f"{rid}: confirmed non-compliance / confirmed inability")
            continue

        required_scope = item.get("required_scope", "company")
        evidence_scope = item.get("evidence_scope", required_scope)
        if required_scope == "personnel" and evidence_scope != "personnel":
            hold.append(f"{rid}: only company-level certification on file; a personnel-specific "
                        f"requirement cannot be satisfied by company-level evidence alone")
            continue

        if item.get("expired"):
            hold.append(f"{rid}: evidence expired, renewal status not yet confirmed")
            continue

        if item.get("label") != "CONFIRMED":
            hold.append(f"{rid}: evidence is {item.get('label')}, requires CONFIRMED")

    if blocked:
        return "BLOCKED", blocked
    if hold:
        return "HOLD", hold
    return "PASS", []


def evaluate_deadline_gate(effective_hours: float, minimum_required_hours: float = 8.0) -> tuple[str, list[str]]:
    if effective_hours <= 0:
        return "BLOCKED", ["Deadline has already passed (zero effective business hours remain)"]
    if effective_hours < minimum_required_hours:
        return "HOLD", [
            f"Only {effective_hours}h of effective preparation time remains, below the "
            f"{minimum_required_hours}h minimum"
        ]
    return "PASS", []


def evaluate_partner_oem_gate(requires_partner: bool, partner_evidence: dict | None) -> tuple[str, list[str]]:
    if not requires_partner:
        return "PASS", []
    if partner_evidence is None:
        return "HOLD", ["Partner/OEM authorization is required but no evidence has been recorded"]
    if partner_evidence.get("confirmed_non_compliance"):
        return "BLOCKED", ["Partner/OEM authorization confirmed unavailable"]
    if partner_evidence.get("label") == "CONFIRMED" and not partner_evidence.get("expired"):
        return "PASS", []
    return "HOLD", ["Partner/OEM authorization is not yet CONFIRMED or has expired"]


_MOBILIZATION_MAP = {
    "available": ("PASS", []),
    "unknown": ("HOLD", ["Resource availability for this timeline has not been confirmed"]),
    "constrained": ("HOLD", ["Personnel/equipment are constrained for this timeline"]),
    "unavailable": ("BLOCKED", ["Confirmed: no available personnel/equipment for this timeline"]),
}


def evaluate_mobilization_resources_gate(status: str) -> tuple[str, list[str]]:
    return _MOBILIZATION_MAP.get(status, ("HOLD", [f"Unrecognized mobilization status: {status!r}"]))


_GEOGRAPHY_MAP = {
    "in_range": ("PASS", []),
    "unknown": ("HOLD", ["Site location has not yet been confirmed against serviceable range"]),
    "out_of_range": ("BLOCKED", ["Confirmed: site is outside current serviceable/mobilization range"]),
}


def evaluate_geography_logistics_gate(status: str) -> tuple[str, list[str]]:
    return _GEOGRAPHY_MAP.get(status, ("HOLD", [f"Unrecognized geography status: {status!r}"]))


_TAXONOMY_GATE_MAP = {
    "IN_TAXONOMY": "PASS",
    "PENDING_CLASSIFICATION": "HOLD",
    "AMBIGUOUS_METHOD_PENDING": "HOLD",
    "BLOCKED_CAPABILITY_GAP": "BLOCKED",
}


def evaluate_gates(gate_inputs: dict) -> dict:
    """gate_inputs keys: evidence_items, effective_hours, minimum_required_hours,
    requires_partner, partner_evidence, mobilization_status, geography_status, taxonomy_status.
    """
    results = {
        "qualification_evidence": evaluate_qualification_evidence_gate(gate_inputs.get("evidence_items", [])),
        "deadline": evaluate_deadline_gate(
            gate_inputs.get("effective_hours", 0.0), gate_inputs.get("minimum_required_hours", 8.0)
        ),
        "partner_oem": evaluate_partner_oem_gate(
            gate_inputs.get("requires_partner", False), gate_inputs.get("partner_evidence")
        ),
        "mobilization_resources": evaluate_mobilization_resources_gate(
            gate_inputs.get("mobilization_status", "unknown")
        ),
        "geography_logistics": evaluate_geography_logistics_gate(
            gate_inputs.get("geography_status", "unknown")
        ),
    }

    taxonomy_status = gate_inputs.get("taxonomy_status", "PENDING_CLASSIFICATION")
    taxonomy_gate = _TAXONOMY_GATE_MAP.get(taxonomy_status, "HOLD")
    if taxonomy_status != "OUT_OF_TAXONOMY":
        # OUT_OF_TAXONOMY is a scope mismatch, not a gate failure — handled by the resolver below,
        # not merged into the five hard gates.
        results["taxonomy_capability"] = (
            taxonomy_gate,
            [] if taxonomy_gate == "PASS" else [gate_inputs.get("taxonomy_reason", "Taxonomy fit not confirmed")],
        )

    statuses = [status for status, _ in results.values()]
    if "BLOCKED" in statuses:
        hard_gate_status = "BLOCKED"
    elif "HOLD" in statuses:
        hard_gate_status = "HOLD"
    else:
        hard_gate_status = "PASS"

    return {
        "gates": {name: {"status": status, "reasons": reasons} for name, (status, reasons) in results.items()},
        "hard_gate_status": hard_gate_status,
        "taxonomy_status": taxonomy_status,
    }


def resolve_effective_recommendation(hard_gate_status: str, score_tier: str, taxonomy_status: str = "IN_TAXONOMY") -> str:
    """Decision precedence per references/decision-contract.md — never let score bypass a gate."""
    if taxonomy_status == "OUT_OF_TAXONOMY":
        return "ARCHIVE"
    if hard_gate_status == "BLOCKED":
        return "BLOCKED"
    if hard_gate_status == "HOLD":
        return "HOLD"
    return score_tier


def resolve_a1_action(
    hard_gate_status: str,
    score_tier: str,
    taxonomy_status: str = "IN_TAXONOMY",
    user_requested_pack: bool = False,
) -> str:
    if taxonomy_status == "OUT_OF_TAXONOMY":
        return "NONE"
    if hard_gate_status == "PASS" and score_tier == "HOT_PURSUE":
        return "A1_PREPARED"
    if user_requested_pack:
        return "AVAILABLE_ON_REQUEST"
    return "NONE"
