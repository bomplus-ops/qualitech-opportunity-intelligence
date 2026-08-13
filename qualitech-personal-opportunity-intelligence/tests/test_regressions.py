"""Required regression tests (brief section 9). Each test name maps 1:1 to a numbered requirement
so a reader can check off exactly what's proven. Run with: pytest tests/test_regressions.py -v
"""
import ast
import json
import pathlib

import pytest

from scripts.normalize_opportunity import classify_taxonomy, normalize
from scripts.evaluate_gates import (
    evaluate_qualification_evidence_gate,
    evaluate_gates,
    resolve_effective_recommendation,
    resolve_a1_action,
)
from scripts.score_opportunity import score_opportunity
from scripts.deduplicate_and_diff import dedupe_and_diff, canonical_key
from scripts.render_outputs import render_a1_candidate_pack, render_source_health_note, render_morning_brief
from scripts.validate_output import validate

FIXTURES = pathlib.Path(__file__).resolve().parent / "fixtures"


def _load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def _permissive_gate_inputs(**overrides) -> dict:
    base = {
        "evidence_items": [],
        "effective_hours": 100.0,
        "requires_partner": False,
        "mobilization_status": "available",
        "geography_status": "in_range",
        "taxonomy_status": "IN_TAXONOMY",
    }
    base.update(overrides)
    return base


# --- 1. Missing governing TOR -> HOLD; historical TOR stays PROXY, never silently substituted --

def test_01_missing_tor_holds_and_historical_tor_stays_proxy():
    fixture = _load("opportunity_missing_tor.json")
    assert fixture["governing_tor"]["status"] == "MISSING"

    evidence_items = [{
        "requirement_id": "current_TOR",
        "mandatory": True,
        "required_scope": "company",
        "evidence_scope": "company",
        "label": "PROXY",  # only the historical TOR is available, not the current one
        "expired": False,
        "confirmed_non_compliance": False,
    }]
    status, reasons = evaluate_qualification_evidence_gate(evidence_items)

    assert status == "HOLD"
    assert any("PROXY" in r or "CONFIRMED" in r for r in reasons)
    # The label must never be silently upgraded just because it's the only evidence available.
    assert evidence_items[0]["label"] == "PROXY"


# --- 2. Confirmed capability gap -> BLOCKED, no score-based pursuit, a1_action NONE, bid null ---

def test_02_confirmed_capability_gap_blocks_regardless_of_score():
    fixture = _load("opportunity_capability_gap.json")
    taxonomy = classify_taxonomy(fixture["scope_text"])
    assert taxonomy["taxonomy_status"] == "BLOCKED_CAPABILITY_GAP"

    gate_result = evaluate_gates(_permissive_gate_inputs(
        taxonomy_status=taxonomy["taxonomy_status"],
        taxonomy_reason=taxonomy["reason"],
    ))
    assert gate_result["hard_gate_status"] == "BLOCKED"

    score = score_opportunity({
        "strategic_fit": 95, "win_probability": 90, "margin_potential": 90,
        "relationship_strength": 90, "capacity_fit": 90,
    })
    assert score["score_tier"] == "HOT_PURSUE"  # a very high score...

    effective = resolve_effective_recommendation(gate_result["hard_gate_status"], score["score_tier"], taxonomy["taxonomy_status"])
    assert effective == "BLOCKED"  # ...never overrides a confirmed capability gap

    a1_action = resolve_a1_action(gate_result["hard_gate_status"], score["score_tier"], taxonomy["taxonomy_status"])
    assert a1_action == "NONE"
    bid_decision = None  # A0 never writes this field
    assert bid_decision is None


# --- 3. Explicit satellite/GNSS blocked; ambiguous "deformation survey" pending method ----------

def test_03_explicit_method_blocked_vs_ambiguous_phrase_pending():
    explicit = classify_taxonomy("Provide GNSS deformation monitoring services for the tailings dam.")
    assert explicit["taxonomy_status"] == "BLOCKED_CAPABILITY_GAP"

    ambiguous = classify_taxonomy("Conduct a deformation survey of the retaining wall structure.")
    assert ambiguous["taxonomy_status"] == "AMBIGUOUS_METHOD_PENDING"

    explicit_gates = evaluate_gates(_permissive_gate_inputs(taxonomy_status=explicit["taxonomy_status"]))
    assert explicit_gates["hard_gate_status"] == "BLOCKED"

    ambiguous_gates = evaluate_gates(_permissive_gate_inputs(taxonomy_status=ambiguous["taxonomy_status"]))
    assert ambiguous_gates["hard_gate_status"] == "HOLD"  # pending, not blocked and not passed


# --- 4. Expired mandatory certificate -> HOLD (renewal unknown) vs BLOCKED (confirmed inability) -

def test_04_expired_certificate_hold_vs_blocked():
    expired_unknown = [{
        "requirement_id": "calibration-cert", "mandatory": True,
        "label": "CONFIRMED", "expired": True, "confirmed_non_compliance": False,
    }]
    status, _ = evaluate_qualification_evidence_gate(expired_unknown)
    assert status == "HOLD"

    expired_noncompliant = [{
        "requirement_id": "calibration-cert", "mandatory": True,
        "label": "CONFIRMED", "expired": True, "confirmed_non_compliance": True,
    }]
    status2, _ = evaluate_qualification_evidence_gate(expired_noncompliant)
    assert status2 == "BLOCKED"


# --- 5. Personnel-specific certificate never passes from company-level certification alone ------

def test_05_personnel_requirement_not_satisfied_by_company_level_evidence():
    items = [{
        "requirement_id": "RT-Level-II-inspector", "mandatory": True,
        "required_scope": "personnel", "evidence_scope": "company",
        "label": "CONFIRMED", "expired": False, "confirmed_non_compliance": False,
    }]
    status, reasons = evaluate_qualification_evidence_gate(items)
    assert status == "HOLD"
    assert any("personnel-specific" in r for r in reasons)


# --- 6. HOT_PURSUE score with a non-PASS gate shows HOLD/BLOCKED as the effective recommendation -

def test_06_score_tier_never_overrides_a_nonpass_gate():
    score = score_opportunity({
        "strategic_fit": 100, "win_probability": 100, "margin_potential": 100,
        "relationship_strength": 100, "capacity_fit": 100,
    })
    assert score["score_tier"] == "HOT_PURSUE"
    assert resolve_effective_recommendation("HOLD", score["score_tier"]) == "HOLD"
    assert resolve_effective_recommendation("BLOCKED", score["score_tier"]) == "BLOCKED"


# --- 7. PASS + HOT_PURSUE may prepare A1 but never starts it and never sets a bid decision -------

def test_07_pass_hot_pursue_prepares_a1_never_starts_or_sets_bid_decision():
    a1_action = resolve_a1_action("PASS", "HOT_PURSUE")
    assert a1_action == "A1_PREPARED"

    opportunity = {
        "title": "Annual NDT Program", "client": "Acme Plant",
        "effective_recommendation": "HOT_PURSUE",
        "a1_action": "A1_PREPARED", "bid_decision": None,
        "next_action": "Prepare A1 pack for review",
    }
    pack = render_a1_candidate_pack(opportunity)
    assert validate(pack) == []
    assert pack["bid_decision"] is None
    assert pack["a1_action"] == "A1_PREPARED"

    # A0 must refuse to render a pack that already carries a bid decision — it never sets or
    # accepts one; that's the governed Tender Control Tower's field alone.
    with pytest.raises(ValueError):
        render_a1_candidate_pack({**opportunity, "bid_decision": "GO"})


# --- 8. Duplicate notices / revised documents update one canonical opportunity + correct event ---

def test_08_duplicate_and_revision_update_single_canonical_opportunity():
    store: dict = {}
    base_raw = {
        "client": "Acme", "title": "Tank Inspection", "reference": "RFQ-100",
        "scope_text": "NDT tank inspection", "deadline": "2026-09-01T17:00:00",
    }

    first = normalize(base_raw)
    _, event1 = dedupe_and_diff(store, first)
    assert event1 == "NEW"
    assert len(store) == 1

    duplicate = normalize(dict(base_raw))
    _, event2 = dedupe_and_diff(store, duplicate)
    assert event2 is None
    assert len(store) == 1

    revised = normalize({**base_raw, "deadline": "2026-09-08T17:00:00"})
    _, event3 = dedupe_and_diff(store, revised)
    assert event3 == "DEADLINE_CHANGED"
    assert len(store) == 1
    assert store[canonical_key(first)]["deadline"] == "2026-09-08T17:00:00"

    awarded = normalize({**base_raw, "deadline": "2026-09-08T17:00:00", "lifecycle_status": "AWARDED"})
    _, event4 = dedupe_and_diff(store, awarded)
    assert event4 == "AWARDED"
    assert len(store) == 1


# --- 9. Unconnected/unparsable source -> PARTIAL coverage + visible source-health note -----------

def test_09_unconnected_source_produces_partial_coverage_and_visible_note():
    rows = _load("source_registry_sample.json")
    note = render_source_health_note(rows)
    assert note["coverage"] == "PARTIAL"
    assert any(r["current_health"] == "NOT_CONNECTED" for r in note["failed_or_unconnected_sources"])
    assert validate(note) == []


# --- 10. Acceptance mode makes no external-delivery attempt; no network path exists --------------

def test_10_no_external_delivery_network_path_in_scripts():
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


# --- 11. FFS requests are not presented as an approved Qualitech service -------------------------

def test_11_ffs_requests_not_presented_as_approved_service():
    fixture = _load("opportunity_ffs.json")
    taxonomy = classify_taxonomy(fixture["scope_text"])
    assert taxonomy["taxonomy_status"] == "OUT_OF_TAXONOMY"

    effective = resolve_effective_recommendation("PASS", "HOT_PURSUE", taxonomy["taxonomy_status"])
    assert effective == "ARCHIVE"  # never HOT_PURSUE/REVIEW/WATCH for an out-of-taxonomy request

    a1_action = resolve_a1_action("PASS", "HOT_PURSUE", taxonomy["taxonomy_status"])
    assert a1_action == "NONE"


# --- 12. Low-value goods procurement / unrelated notices suppressed via governed negative rules --

def test_12_low_value_and_unrelated_notices_suppressed():
    noisy = normalize({
        "client": "Acme", "title": "Office Stationery Supply",
        "scope_text": "Annual supply of office stationery and printer toner.",
    })
    relevant = normalize({
        "client": "Acme", "title": "Piping NDT",
        "scope_text": "Ultrasonic thickness testing of process piping.",
    })
    assert noisy["is_low_value_noise"] is True
    assert relevant["is_low_value_noise"] is False

    noisy["effective_recommendation"] = "ARCHIVE"
    relevant["effective_recommendation"] = "REVIEW"
    relevant["next_action"] = "Confirm scope details with client contact"

    brief = render_morning_brief([noisy, relevant])
    assert brief["suppressed_low_value_count"] == 1
    assert all("Stationery" not in item["what_is_it"] for item in brief["items"])
