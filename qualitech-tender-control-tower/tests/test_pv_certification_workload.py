"""Regression tests for scripts/pv_certification_workload.py.

Run from within this skill's own directory:  python3 -m pytest tests/test_pv_certification_workload.py -v

The values asserted here are the ones a reviewer would challenge first: that the population
reconciles to the client's own BOQ, that the field model is driven by counted data rather than
guessed incidence, that sell rates never leak into a cost build, and that the model refuses to
price a role it has no rate for.
"""
import pytest

from scripts import pv_certification_workload as m


# --- population reconciliation -----------------------------------------------------------------

def test_document_groups_reconcile_to_the_tor_price_form():
    assert m.TOTAL_VESSELS == 994
    assert [g.qty for g in m.DOCUMENT_GROUPS.values()] == [443, 56, 303, 154, 38]


def test_field_population_reconciles_to_the_client_data_gap_workbook():
    # 51 missing drawing + 399 missing inspection - 40 missing both = 410 unique rows.
    f = m.FIELD
    assert f.missing_drawing_only + f.missing_inspection_only + f.missing_both == f.total == 410
    assert f.missing_drawing_only + f.missing_both == 51      # missing drawing, either way
    assert f.missing_inspection_only + f.missing_both == 399  # missing inspection, either way


def test_insulation_counts_reconcile_and_cover_the_whole_population():
    f = m.FIELD
    assert f.insulated + f.not_insulated + f.insulation_not_stated == f.total
    assert f.insulated_hot_service + f.insulated_cold_service == f.insulated


def test_ut_population_excludes_the_drawing_only_cases():
    # The 11 drawing-only vessels need photographs and dimensions, not thickness readings, so
    # they must not pull insulation or scaffold cost.
    assert m.FIELD.ut_required == 399
    assert m.FIELD.dimensional_capture_required == 51


# --- the field model must be counted, not guessed ----------------------------------------------

def test_insulation_cost_uses_the_counted_population_not_an_incidence_assumption():
    result = m.insulation_cost()
    assert result["vessels"] == 190
    assert result["cost_thb"] == 190 * m.INSULATION_UNIT_COST_THB["blended"]


def test_field_plan_covers_every_vessel_in_the_gap_population():
    plan = m.field_plan()
    covered = (
        plan["insulated_ut_vessels"]
        + plan["uninsulated_ut_vessels"]
        + plan["dimensional_only_vessels"]
    )
    assert covered == m.FIELD.total


def test_insulated_vessels_are_slower_than_uninsulated_ones():
    p = m.PRODUCTIVITY_VESSELS_PER_TEAM_DAY
    assert p["insulated_ut"] < p["uninsulated_ut"] < p["dimensional_only"]


def test_field_campaign_fits_inside_the_ninety_day_window():
    assert m.field_plan()["fits_in_project_window"]


def test_access_cost_is_reported_as_a_band_because_elevation_data_is_missing():
    low = m.access_cost("low")["cost_thb"]
    base = m.access_cost("base")["cost_thb"]
    high = m.access_cost("high")["cost_thb"]
    assert low < base < high
    assert m.access_cost("base")["evidence"] == "TBC"


def test_mobile_access_strategy_is_cheaper_than_erecting_scaffold_everywhere():
    all_scaffold = m.access_cost("base", mobile_share=0.0)["cost_thb"]
    planned = m.access_cost("base")["cost_thb"]
    assert planned < all_scaffold


# --- rate discipline ---------------------------------------------------------------------------

def test_sell_rates_are_never_used_as_costs():
    sell = m.engineering_cost("sell")["total_thb"]
    blended = m.engineering_cost("blended_cost")["total_thb"]
    assert blended < sell
    # cost_basis must be built on a cost basis, not the rate card.
    assert m.cost_basis()["components"]["engineering"]["basis"] == "blended_cost"


def test_unknown_role_returns_none_rather_than_zero():
    assert m.role_hourly_rate("welding_robot") is None


def test_unknown_rate_basis_raises():
    with pytest.raises(ValueError):
        m.role_hourly_rate("engineer", "made_up_basis")


def test_internal_cost_is_below_contract_hire_for_every_role():
    for role, internal in m.DESK_ROLE_INTERNAL_COST_DAY_RATES_THB.items():
        assert internal < m.DESK_ROLE_CONTRACT_HIRE_DAY_RATES_THB[role], role


# --- workload shape ----------------------------------------------------------------------------

def test_per_vessel_effort_rises_monotonically_with_missing_documentation():
    per_vessel = {
        gid: sum(m.group_hours(gid).values()) / m.DOCUMENT_GROUPS[gid].qty
        for gid in m.DOCUMENT_GROUPS
    }
    assert per_vessel["G1"] < per_vessel["G3"] < per_vessel["G4"] < per_vessel["G5"]


def test_pe_hours_per_vessel_rise_with_missing_documentation():
    norms = m.GROUP_NORMS
    assert norms["G1"].t10_pe_h < norms["G3"].t10_pe_h < norms["G4"].t10_pe_h < norms["G5"].t10_pe_h


def test_repeat_design_lever_reduces_design_work_but_not_mdr_or_forms():
    with_lever = m.group_hours("G1", apply_repeat_lever=True)
    without = m.group_hours("G1", apply_repeat_lever=False)
    assert with_lever["engineer"] < without["engineer"]
    # T5 MDR review, T6 integrity, T7 forms and T9 QA are per-vessel regardless of design reuse.
    for role in ("corrosion_engineer", "technical_writer", "qa_engineer", "document_engineer"):
        assert with_lever[role] == without[role]


def test_group_one_carries_a_verification_escape_allowance():
    assert m.G1_VERIFICATION_ESCAPE_RATE > 0
    hours = m.pe_hours()
    assert hours["G1_escape"] > 0


def test_pe_workload_fits_one_engineer_but_leaves_no_slack_for_absence():
    pe = m.pe_cost()
    assert pe["required_pe_days"] < m.PROJECT_WORKING_DAYS
    # Above 70% utilisation on a non-delegable statutory signature, a named backup is not optional.
    assert pe["utilisation_vs_working_days"] > 0.70
    assert m.PE_FEE_STRUCTURE_THB["backup_pe_allowance"] > 0


def test_capacity_check_shows_the_desk_workload_exceeds_pis_a_spare_capacity():
    cap = m.capacity_check()
    assert cap["required_fte"] > cap["available_fte"]
    assert cap["shortfall_fte"] > 0


# --- cost assembly -----------------------------------------------------------------------------

def test_material_identification_is_costed_for_the_undocumented_vessels():
    pmi = m.pmi_cost()
    assert pmi["vessels"] >= m.DOCUMENT_GROUPS["G5"].qty
    assert pmi["cost_thb"] > 0


def test_base_cost_is_direct_plus_the_three_burden_rates():
    b = m.cost_basis()
    expected = b["direct_cost_thb"] * (
        1 + m.BURDEN["overhead_pct"] + m.BURDEN["risk_contingency_pct"]
        + m.BURDEN["working_capital_pct"]
    )
    assert b["base_cost_thb"] == pytest.approx(expected)


def test_group_one_carries_no_planned_field_cost():
    # Group 1 is document-complete, so it generates no planned site visit.
    assert m.group_unit_cost()["G1"]["field_cost_thb"] == 0.0


def test_group_direct_costs_exclude_project_fixed_costs_by_design():
    allocated = sum(v["direct_cost_thb"] for v in m.group_unit_cost().values())
    direct = m.cost_basis()["direct_cost_thb"]
    # The shortfall is exactly the project-level items that belong to no single group.
    assert allocated < direct


def test_direct_cost_per_vessel_rises_with_missing_documentation():
    per_vessel = {
        gid: v["direct_cost_per_vessel_thb"] for gid, v in m.group_unit_cost().items()
    }
    assert per_vessel["G1"] < per_vessel["G3"] < per_vessel["G4"] < per_vessel["G5"]


def test_price_for_gp_round_trips_through_margin_at_price():
    price = m.price_for_gp(0.15)
    assert m.margin_at_price(price)["gp_pct"] == pytest.approx(0.15)


def test_price_for_gp_rejects_impossible_margins():
    with pytest.raises(ValueError):
        m.price_for_gp(1.0)


def test_the_seven_point_one_four_million_draft_price_does_not_cover_cost():
    # The draft carried in Price_Basis_PR1121000933_v1.xlsx.
    result = m.margin_at_price(7_140_317)
    assert not result["covers_cost"]
