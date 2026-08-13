"""12 required regression tests for the A1-A7 Tender Control Tower, mirroring the rigor of the
A0 skill's suite. Run with: pytest tests/test_regressions.py -v

Note: this package's internal modules import each other as `scripts.xxx` (absolute, matching the
A0 skill's own convention). Because both skills' packages are literally named `scripts`, this
suite must be run as its own pytest invocation (cd into this skill's directory first) rather than
collected together with the A0 skill's tests in one process — combining them risks a top-level
module-name collision. Each skill is designed to be installed and tested independently anyway
(see each SKILL.md's install instructions).
"""
import ast
import json
import pathlib
from datetime import datetime, timezone

import pytest

from scripts import pipeline

FIXTURES = pathlib.Path(__file__).resolve().parent / "fixtures"


def _load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def _future_time() -> datetime:
    return datetime(2026, 8, 20, tzinfo=timezone.utc)


_LINE_ITEMS = [{
    "description": "UT Piping Inspection", "quantity": 40, "unit_rate": 25.0,
    "source": "2026 rate card", "is_assumption": False,
}]
_REQUIREMENTS = [{
    "requirement_id": "UT Piping Inspection", "description": "UT inspection of process piping",
    "mandatory": True, "quantity": 40, "matched_evidence_id": "ev-ut-cert",
}]


def _build_case_through_a5(bid_decision="GO", conditions=None, deadline_override=None, tor_revision_override=None):
    case = pipeline.run_a1(_load("handoff_payload_pass_hot_pursue.json"))
    case = pipeline.run_a2_confirm(case, bid_decision, conditions=conditions)

    costing = pipeline.run_a3(case, _LINE_ITEMS)
    technical = pipeline.run_a4(case, _REQUIREMENTS)
    if tor_revision_override:
        costing = {**costing, "tor_revision": tor_revision_override}

    deadline = deadline_override or case["deadline_calculation"]["raw_deadline"]
    commercial = pipeline.run_a5(
        case, costing, technical, deadline=deadline,
        certificate_claims=[{"description": "UT Level II certified inspectors", "evidence_id": "ev-ut-cert"}],
    )

    case["costing"], case["technical"], case["commercial"] = costing, technical, commercial
    return case


# --- 1. NO_GO halts the pipeline permanently — A3-A7 never run -----------------------------------

def test_01_no_go_halts_pipeline_permanently():
    case = pipeline.run_a1(_load("handoff_payload_pass_hot_pursue.json"))
    case = pipeline.run_a2_confirm(case, "NO_GO")
    assert case["bid_decision"] == "NO_GO"
    with pytest.raises(ValueError):
        pipeline.run_a3(case, _LINE_ITEMS)
    with pytest.raises(ValueError):
        pipeline.run_a4(case, _REQUIREMENTS)


# --- 2. A recommendation never auto-becomes the formal bid_decision ------------------------------

def test_02_recommendation_never_auto_becomes_bid_decision():
    case = pipeline.run_a1(_load("handoff_payload_pass_hot_pursue.json"))
    recommended = pipeline.run_a2_recommend(case, {"capacity_available": True, "competition_level": "low"})
    assert recommended == "GO"
    assert case["bid_decision"] is None  # recommending does not write the field

    confirmed_case = pipeline.run_a2_confirm(case, recommended)
    assert confirmed_case["bid_decision"] == "GO"
    assert case["bid_decision"] is None  # original case object is untouched


# --- 3. CONDITIONAL_GO with an unresolved condition blocks A7 ------------------------------------

def test_03_conditional_go_unresolved_condition_blocks_a7():
    case = _build_case_through_a5(bid_decision="CONDITIONAL_GO", conditions=["Client to confirm site access window"])
    case["qa_findings"] = []
    result = pipeline.run_a7(case)
    assert result["submission_readiness"] == "NOT_READY"
    assert any("unresolved condition" in r for r in result["blocking_reasons"])

    case["conditions"] = [{"description": "Client to confirm site access window", "status": "RESOLVED"}]
    result2 = pipeline.run_a7(case)
    assert result2["submission_readiness"] == "READY"


# --- 4. Quantity mismatch between costing and technical is flagged to the owning stage -----------

def test_04_quantity_mismatch_flagged_to_owning_stage():
    case = _build_case_through_a5()
    case["costing"] = {**case["costing"], "quantities_by_item": {"UT Piping Inspection": 30}}  # technical says 40
    findings = pipeline.run_a6(case, current_time=_future_time())
    quantity_findings = [f for f in findings if f["check"] == "quantity_consistency"]
    assert len(quantity_findings) == 1
    assert quantity_findings[0]["owning_stage"] == "A3"


# --- 5. TOR revision mismatch across stages is flagged --------------------------------------------

def test_05_revision_mismatch_flagged():
    case = _build_case_through_a5(tor_revision_override="Rev B")
    findings = pipeline.run_a6(case, current_time=_future_time())
    revision_findings = [f for f in findings if f["check"] == "revision_consistency"]
    assert any(f["owning_stage"] == "A3" for f in revision_findings)


# --- 6. A certificate claim not backed by CONFIRMED evidence is blocked --------------------------

def test_06_unbacked_certificate_claim_blocked():
    case = _build_case_through_a5()
    case["commercial"] = {**case["commercial"], "certificate_claims": [{"description": "Fake cert", "evidence_id": "does-not-exist"}]}
    findings = pipeline.run_a6(case, current_time=_future_time())
    assert any(f["check"] == "certificate_claims" for f in findings)


# --- 7. A gate that was PASS at handoff but has since expired is caught as a false PASS -----------

def test_07_false_pass_detected_when_evidence_expired():
    case = _build_case_through_a5()
    case["gate_snapshot"]["gates"]["qualification_evidence"]["evidence_valid_until"] = "2026-08-01T00:00:00+00:00"
    findings = pipeline.run_a6(case, current_time=datetime(2026, 8, 15, tzinfo=timezone.utc))
    assert any(f["check"] == "no_false_pass" and f["owning_stage"] == "A2" for f in findings)


# --- 8. A7 readiness requires BOTH a confirmed decision AND a clean A6 pass -----------------------

def test_08_a7_readiness_requires_confirmed_decision_and_clean_qa():
    case = _build_case_through_a5()
    case["qa_findings"] = pipeline.run_a6(case, current_time=_future_time())
    assert case["qa_findings"] == []  # clean baseline case

    result = pipeline.run_a7(case)
    assert result["submission_readiness"] == "READY"

    case_with_finding = dict(case)
    case_with_finding["qa_findings"] = [{"check": "x", "severity": "BLOCKING", "owning_stage": "A3", "detail": "..."}]
    result2 = pipeline.run_a7(case_with_finding)
    assert result2["submission_readiness"] == "NOT_READY"


# --- 9. No external submission network path exists; A7 never marks anything submitted ------------

def test_09_no_external_submission_network_path():
    scripts_dir = pathlib.Path(__file__).resolve().parent.parent / "scripts"
    forbidden_modules = {"smtplib", "requests", "urllib", "http", "socket", "ftplib", "httpx"}
    offending = []
    for path in scripts_dir.glob("*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".")[0] in forbidden_modules:
                        offending.append(f"{path.name}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module.split(".")[0] in forbidden_modules:
                    offending.append(f"{path.name}: from {node.module} import ...")
    assert offending == [], f"Found forbidden network-capable imports: {offending}"

    result = pipeline.run_a7(_build_case_through_a5())
    assert result["submitted"] is False


# --- 10. Incomplete A1 intake blocks A2 rather than silently proceeding --------------------------

def test_10_incomplete_intake_blocks_a2():
    payload = _load("handoff_payload_pass_hot_pursue.json")
    del payload["evidence_ledger"]
    case = pipeline.run_a1(payload)
    assert case["intake_status"] == "INCOMPLETE"
    assert "evidence_ledger" in case["missing_required_fields"]
    with pytest.raises(ValueError):
        pipeline.run_a2_recommend(case, {})


# --- 11. A3 (costing) and A4 (technical) are order-independent — true parallel stages -------------

def test_11_parallel_costing_and_technical_are_order_independent():
    case = pipeline.run_a1(_load("handoff_payload_pass_hot_pursue.json"))
    case = pipeline.run_a2_confirm(case, "GO")

    costing_first = pipeline.run_a3(case, _LINE_ITEMS)
    technical_after = pipeline.run_a4(case, _REQUIREMENTS)

    technical_first = pipeline.run_a4(case, _REQUIREMENTS)
    costing_after = pipeline.run_a3(case, _LINE_ITEMS)

    assert costing_first == costing_after
    assert technical_first == technical_after


# --- 12. An undocumented pricing assumption is rejected outright, not silently priced -------------

def test_12_undocumented_pricing_assumption_rejected():
    case = pipeline.run_a1(_load("handoff_payload_pass_hot_pursue.json"))
    case = pipeline.run_a2_confirm(case, "GO")
    bad_line_items = [{
        "description": "Mobilization", "quantity": 1, "unit_rate": 500.0,
        "source": None, "is_assumption": True,  # no assumption_note
    }]
    with pytest.raises(ValueError):
        pipeline.run_a3(case, bad_line_items)
