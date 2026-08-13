"""A6: Independent QA. Every check here only reports findings — none of them edit A3/A4/A5
output. See references/a6-qa-checklist.md for what each check means and why.
"""
from __future__ import annotations

from datetime import datetime, timezone


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def check_quantity_consistency(costing: dict, technical: dict) -> list[dict]:
    findings = []
    cost_quantities = costing.get("quantities_by_item", {})
    tech_quantities = technical.get("quantities_by_requirement", {})
    for req_desc, qty in tech_quantities.items():
        for cost_desc, cost_qty in cost_quantities.items():
            if req_desc.lower() in cost_desc.lower() or cost_desc.lower() in req_desc.lower():
                if cost_qty != qty:
                    findings.append({
                        "check": "quantity_consistency", "severity": "BLOCKING", "owning_stage": "A3",
                        "detail": f"Technical scope states {qty} for {req_desc!r} but costing prices {cost_qty}",
                    })
                break
    return findings


def check_revision_consistency(costing: dict, technical: dict, commercial: dict, source_revision) -> list[dict]:
    findings = []
    for stage, rev in (
        ("A3", costing.get("tor_revision")),
        ("A4", technical.get("tor_revision")),
        ("A5", commercial.get("tor_revision")),
        ("A5", commercial.get("technical_tor_revision")),
    ):
        if rev != source_revision:
            findings.append({
                "check": "revision_consistency", "severity": "BLOCKING", "owning_stage": stage,
                "detail": f"{stage} references TOR revision {rev!r}, expected {source_revision!r}",
            })
    return findings


def check_deadline_consistency(commercial: dict, intake_deadline) -> list[dict]:
    if commercial.get("deadline") != intake_deadline:
        return [{
            "check": "deadline_consistency", "severity": "BLOCKING", "owning_stage": "A5",
            "detail": f"Commercial deadline {commercial.get('deadline')!r} does not match intake deadline {intake_deadline!r}",
        }]
    return []


def check_exclusion_consistency(technical: dict, commercial: dict) -> list[dict]:
    missing = [e for e in technical.get("exclusions", []) if e not in commercial.get("exclusions", [])]
    if missing:
        return [{
            "check": "exclusion_consistency", "severity": "BLOCKING", "owning_stage": "A5",
            "detail": f"Technical exceptions not carried into commercial exclusions: {missing}",
        }]
    return []


def check_certificate_claims(commercial: dict, evidence_ledger: list[dict]) -> list[dict]:
    findings = []
    evidence_by_id = {e["evidence_id"]: e for e in evidence_ledger}
    for claim in commercial.get("certificate_claims", []):
        evidence = evidence_by_id.get(claim.get("evidence_id"))
        if not evidence or evidence.get("label") != "CONFIRMED":
            findings.append({
                "check": "certificate_claims", "severity": "BLOCKING", "owning_stage": "A5",
                "detail": f"Claim {claim.get('description')!r} is not backed by CONFIRMED evidence",
            })
    return findings


def check_pricing_assumptions_documented(costing: dict) -> list[dict]:
    findings = []
    for item in costing.get("line_items", []):
        if item.get("is_assumption") and not item.get("assumption_note"):
            findings.append({
                "check": "pricing_assumptions_documented", "severity": "BLOCKING", "owning_stage": "A3",
                "detail": f"Line item {item.get('description')!r} lacks a documented assumption note",
            })
    return findings


def check_no_false_pass(gate_snapshot: dict, current_time: datetime | None = None) -> list[dict]:
    findings = []
    current_time = current_time or datetime.now(timezone.utc)
    for gate_name, gate_info in gate_snapshot.get("gates", {}).items():
        if gate_info.get("status") != "PASS":
            continue
        valid_until = gate_info.get("evidence_valid_until")
        if valid_until and _parse(valid_until) < current_time:
            findings.append({
                "check": "no_false_pass", "severity": "BLOCKING", "owning_stage": "A2",
                "detail": f"Gate {gate_name!r} was PASS at handoff but its evidence expired {valid_until}, "
                          f"before this A6 run at {current_time.isoformat()}",
            })
    return findings


def run_qa(tender_case: dict, current_time: datetime | None = None) -> list[dict]:
    costing = tender_case["costing"]
    technical = tender_case["technical"]
    commercial = tender_case["commercial"]
    source_revision = tender_case["canonical_opportunity"].get("tor_revision")
    intake_deadline = tender_case["deadline_calculation"].get("raw_deadline")

    findings: list[dict] = []
    findings += check_quantity_consistency(costing, technical)
    findings += check_revision_consistency(costing, technical, commercial, source_revision)
    findings += check_deadline_consistency(commercial, intake_deadline)
    findings += check_exclusion_consistency(technical, commercial)
    findings += check_certificate_claims(commercial, tender_case["evidence_ledger"])
    findings += check_pricing_assumptions_documented(costing)
    findings += check_no_false_pass(tender_case["gate_snapshot"], current_time)
    return findings
