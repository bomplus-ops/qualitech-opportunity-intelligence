"""Regression tests for scripts/rate_card.py and scripts/tor_requirement_extractor.py, verified
against real excerpts from an actual PTT TOR (SAP PR 1121000906) — not synthetic clean text. Run
with: pytest tests/test_tor_extraction.py -v
"""
import json
import pathlib

from scripts import rate_card
from scripts import tor_requirement_extractor as extractor

FIXTURES = pathlib.Path(__file__).resolve().parent / "fixtures"
_EXCERPTS = json.loads((FIXTURES / "real_tor_excerpts.json").read_text())


def test_registered_capital_extracted_from_real_text():
    result = extractor.extract_registered_capital_minimum(_EXCERPTS["registered_capital"])
    assert result == {"requirement": "minimum_registered_capital", "value_thb": 10_000_000.0, "confidence": "high"}


def test_experience_threshold_extracted_from_real_text():
    result = extractor.extract_project_experience_thresholds(_EXCERPTS["experience_threshold_main"])
    assert result == [{"requirement": "minimum_project_experience_value", "value_thb": 10_000_000.0, "confidence": "high"}]


def test_multiple_experience_thresholds_in_one_document_all_extracted():
    combined = _EXCERPTS["experience_threshold_main"] + "\n" + _EXCERPTS["experience_threshold_rope_access"]
    results = extractor.extract_project_experience_thresholds(combined)
    values = sorted(r["value_thb"] for r in results)
    assert values == [500_000.0, 10_000_000.0]


def test_bid_validity_extracted_from_real_text():
    result = extractor.extract_bid_validity_days(_EXCERPTS["bid_validity"])
    assert result == {"requirement": "bid_validity_days", "value_days": 90, "confidence": "high"}


def test_performance_bond_extracted_from_real_text():
    result = extractor.extract_performance_bond_pct(_EXCERPTS["performance_bond"])
    assert result == {"requirement": "performance_bond_pct", "value_pct": 10.0, "confidence": "high"}


def test_penalty_rate_extracted_from_real_text():
    result = extractor.extract_liquidated_damages_rate(_EXCERPTS["penalty"])
    assert result == {"requirement": "liquidated_damages_pct_per_day", "value_pct_per_day": 0.1, "confidence": "high"}


def test_warranty_days_extracted_from_real_text():
    result = extractor.extract_warranty_days(_EXCERPTS["warranty"])
    assert result == {"requirement": "warranty_days", "value_days": 365, "confidence": "high"}


def test_irrelevant_text_yields_no_false_matches():
    noise = _EXCERPTS["irrelevant_noise"]
    assert extractor.extract_registered_capital_minimum(noise) is None
    assert extractor.extract_bid_validity_days(noise) is None
    assert extractor.extract_performance_bond_pct(noise) is None
    assert extractor.extract_liquidated_damages_rate(noise) is None
    assert extractor.extract_warranty_days(noise) is None
    assert extractor.extract_project_experience_thresholds(noise) == []


def test_extract_all_on_full_real_document_excerpt():
    full_text = "\n".join(
        _EXCERPTS[k] for k in (
            "registered_capital", "experience_threshold_main", "experience_threshold_rope_access",
            "bid_validity", "performance_bond", "penalty", "warranty",
        )
    )
    result = extractor.extract_all(full_text)
    requirement_types = {f["requirement"] for f in result["extracted_requirements"]}
    assert requirement_types == {
        "minimum_registered_capital", "minimum_project_experience_value", "bid_validity_days",
        "performance_bond_pct", "liquidated_damages_pct_per_day", "warranty_days",
    }
    # Two experience-threshold findings (main scope + rope-access subcontractor) plus the five
    # single-match patterns = 7 total.
    assert len(result["extracted_requirements"]) == 7


# --- rate_card.py -----------------------------------------------------------------------------

def test_lab_price_lookup_returns_real_sourced_value():
    result = rate_card.lookup_lab_price("welding_inspection_cswip31_cwi_day")
    assert result == {"unit_price": 14000, "unit": "day"}


def test_lab_price_lookup_unknown_key_returns_none_not_zero():
    assert rate_card.lookup_lab_price("not_a_real_test") is None


def test_labor_rate_lookup_returns_real_sourced_value():
    assert rate_card.lookup_labor_rate("project_manager") == 13000


def test_ndt_field_team_rate_not_yet_available_returns_none_not_fabricated():
    # The source workbook explicitly leaves these blank ("[ENTER RATE]") - must stay None, never
    # silently default to 0 or borrow another role's rate.
    assert rate_card.lookup_labor_rate("iris_team") is None
    assert rate_card.lookup_labor_rate("paut_team") is None


def test_commercial_parameters_match_source_workbook():
    assert rate_card.COMMERCIAL_PARAMETERS["overhead_pct"] == 0.12
    assert rate_card.COMMERCIAL_PARAMETERS["target_gp_pct"] == 0.22
    assert rate_card.RECURRING_COMMERCIAL_DEFAULTS["performance_bond_pct"] == 0.10
    assert rate_card.RECURRING_COMMERCIAL_DEFAULTS["defects_warranty_days"] == 365
