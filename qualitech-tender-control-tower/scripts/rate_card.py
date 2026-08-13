"""Governed rate card feeding A3 costing. Every entry is CONFIRMED and sourced — see
references/rate-card.md for the source document behind each number. lookup_* functions return
None for anything not sourced; callers must treat None as "no rate available," never default to
0 or substitute a different role's/test's rate.
"""
from __future__ import annotations

# Source: "2.LAB Price List 2025.pdf", effective 14-Jan-2025, Qualitech Laboratory Manager.
# THB, excl. VAT, per references/rate-card.md.
LAB_PRICE_LIST_2025 = {
    "tensile_base_metal_ferrous_lt20mm": {"unit_price": 1050, "unit": "specimen"},
    "tensile_base_metal_ferrous_20_50mm": {"unit_price": 1250, "unit": "specimen"},
    "tensile_base_metal_ferrous_gt50mm": {"unit_price": 1650, "unit": "specimen"},
    "tensile_weld_coupon_ferrous": {"unit_price": 1350, "unit": "specimen"},
    "tensile_base_metal_nonferrous_lt20mm": {"unit_price": 1650, "unit": "specimen"},
    "tensile_base_metal_nonferrous_20_50mm": {"unit_price": 1850, "unit": "specimen"},
    "tensile_base_metal_nonferrous_gt50mm": {"unit_price": 2500, "unit": "specimen"},
    "tensile_weld_coupon_nonferrous": {"unit_price": 1850, "unit": "specimen"},
    "tensile_uncertainty_calc_additional": {"unit_price": 400, "unit": "specimen"},
    "bend_base_metal_ferrous": {"unit_price": 850, "unit": "specimen"},
    "bend_base_metal_nonferrous": {"unit_price": 1250, "unit": "specimen"},
    "bend_weld_coupon_ferrous": {"unit_price": 950, "unit": "specimen"},
    "bend_weld_coupon_nonferrous": {"unit_price": 1550, "unit": "specimen"},
    "macro_etching_carbon_steel": {"unit_price": 1200, "unit": "specimen"},
    "macro_etching_nonferrous_stainless": {"unit_price": 1400, "unit": "specimen"},
    "macro_additional_machining": {"unit_price": 500, "unit": "specimen"},
    "macro_additional_machining_hardened": {"unit_price": 2000, "unit": "specimen"},
    "hardness_vickers_hv5_10_30": {"unit_price": 95, "unit": "point"},
    "hardness_brinell": {"unit_price": 250, "unit": "point"},
    "hardness_rockwell": {"unit_price": 250, "unit": "point"},
    "hardness_portable_onsite_day": {"unit_price": 8000, "unit": "day"},
    "hardness_portable_subsequent_repeat": {"unit_price": 100, "unit": "repeat"},
    "impact_nonwelded_30_90c": {"unit_price": 1500, "unit": "specimen"},
    "impact_nonwelded_room_23_30c": {"unit_price": 1000, "unit": "specimen"},
    "impact_nonwelded_neg19_23c": {"unit_price": 1500, "unit": "specimen"},
    "impact_nonwelded_neg60_neg20c": {"unit_price": 1800, "unit": "specimen"},
    "impact_nonwelded_neg119_neg61c": {"unit_price": 2500, "unit": "specimen"},
    "impact_nonwelded_neg195_neg120c": {"unit_price": 3500, "unit": "specimen"},
    "impact_weld_30_90c": {"unit_price": 2000, "unit": "specimen"},
    "impact_weld_room_23_30c": {"unit_price": 1500, "unit": "specimen"},
    "impact_weld_neg19_23c": {"unit_price": 1800, "unit": "specimen"},
    "impact_weld_neg60_neg20c": {"unit_price": 2000, "unit": "specimen"},
    "impact_weld_neg119_neg61c": {"unit_price": 3500, "unit": "specimen"},
    "impact_weld_neg195_neg120c": {"unit_price": 4500, "unit": "specimen"},
    "fillet_weld_break_test": {"unit_price": 1200, "unit": "specimen"},
    "nick_break_test": {"unit_price": 1200, "unit": "specimen"},
    "pmi_oes_lab_ferrous": {"unit_price": 1500, "unit": "point"},
    "pmi_oes_lab_nonferrous": {"unit_price": 3000, "unit": "point"},
    "pmi_oes_lab_minimum_1to3points": {"unit_price": 4500, "unit": "job"},
    "pmi_onsite_chemical_ferrous": {"unit_price": 900, "unit": "point"},
    "pmi_onsite_chemical_nonferrous": {"unit_price": 2400, "unit": "point"},
    "pmi_onsite_minimum_charge_day": {"unit_price": 20000, "unit": "day"},
    "pmi_onsite_weekday_overtime": {"unit_price": 2000, "unit": "hour"},
    "pmi_onsite_holiday_overtime_day": {"unit_price": 8000, "unit": "day"},
    "pmi_onsite_holiday_overtime_after5pm": {"unit_price": 3000, "unit": "hour"},
    "microstructure_etching_1photo": {"unit_price": 2000, "unit": "area"},
    "microstructure_subsequent_photo": {"unit_price": 250, "unit": "photo"},
    "grain_size_first_field": {"unit_price": 3000, "unit": "area"},
    "grain_size_subsequent_area": {"unit_price": 500, "unit": "area"},
    "ferrite_count_analysis": {"unit_price": 3500, "unit": "area"},
    "replica_lab_surface_prep_25x35mm": {"unit_price": 3000, "unit": "film"},
    "replica_lab_stainless_additional": {"unit_price": 200, "unit": "film"},
    "replica_onsite_min_first10films_day": {"unit_price": 25000, "unit": "day"},
    "replica_onsite_subsequent_point": {"unit_price": 2500, "unit": "film"},
    "ferric_chloride_astm_g48_24hr": {"unit_price": 15000, "unit": "specimen"},
    "ferric_chloride_astm_g48_48hr": {"unit_price": 17500, "unit": "specimen"},
    "pitting_astm_g48_72hr": {"unit_price": 20000, "unit": "specimen"},
    "pitting_astm_a923_methodc_24hr": {"unit_price": 15000, "unit": "specimen"},
    "pitting_astm_a923_methodc_48hr": {"unit_price": 17500, "unit": "specimen"},
    "pitting_astm_a923_methodc_72hr": {"unit_price": 20000, "unit": "specimen"},
    "intergranular_astm_a262_practice_a": {"unit_price": 10000, "unit": "specimen"},
    "intergranular_astm_a262_practice_e_24hr": {"unit_price": 15000, "unit": "specimen"},
    "intergranular_astm_a262_practice_e_48hr": {"unit_price": 20000, "unit": "specimen"},
    "intergranular_astm_a262_practice_e_72hr": {"unit_price": 30000, "unit": "specimen"},
    "intergranular_astm_g28": {"unit_price": 20000, "unit": "specimen"},
    "stud_weld_tension_test": {"unit_price": 1350, "unit": "specimen"},
    "shear_strength_test_max200tons": {"unit_price": 1500, "unit": "specimen"},
    "slip_test_max200tons": {"unit_price": 1500, "unit": "specimen"},
    "welding_inspection_cswip31_cwi_day": {"unit_price": 14000, "unit": "day"},
    "welding_inspection_vt2_day": {"unit_price": 7000, "unit": "day"},
    "prepare_sign_pwps": {"unit_price": 4000, "unit": "report"},
    "prepare_sign_pqr": {"unit_price": 3000, "unit": "report"},
    "prepare_sign_wps": {"unit_price": 3000, "unit": "report"},
    "welder_certificate_issue": {"unit_price": 500, "unit": "issue"},
    "welder_card_issue": {"unit_price": 250, "unit": "issue"},
    "cswip31_standby_day": {"unit_price": 11000, "unit": "day"},
    "review_wps_by_client": {"unit_price": 2500, "unit": "report"},
    "review_pqr_by_client": {"unit_price": 2500, "unit": "report"},
}

# Source: RBI_BidPriceWorkbook_Qualitech_v2.0.xlsx, CONFIG tab, PR 1191001085. Real filled rates
# from an actual submitted bid workbook, not a template placeholder.
LABOR_DAY_RATES_THB = {
    "project_manager": 13000,
    "lead_engineer": 12000,
    "corrosion_materials_specialist": 11500,
    "engineer_data_modelling": 9000,
    "qa_technical_reviewer": 10000,
    "technical_writer": 6500,
    "admin_coordinator": 4500,
}

# Source: same RBI workbook CONFIG tab.
COMMERCIAL_PARAMETERS = {
    "overhead_pct": 0.12,
    "contingency_pct": 0.05,
    "target_gp_pct": 0.22,
    "minimum_gp_pct": 0.15,
    "vat_pct": 0.07,
}

# Source: MOC26_PricingFramework.xlsx — team categories are real, rates are explicitly blank
# ("[ENTER RATE]") template placeholders in the source workbook. Do not fabricate values here.
NDT_FIELD_TEAM_DAY_RATES_THB: dict[str, float | None] = {
    "iris_team": None,
    "ect_team_straight_tube": None,
    "ect_team_u_tube": None,
    "rft_team_smooth_tube": None,
    "rft_team_low_fin_tube": None,
    "paut_team": None,
    "rvi_borescope_team_day_shift": None,
    "rvi_borescope_team_night_shift": None,
    "replica_metallographic_team": None,
    "hardness_testing_team": None,
    "ferrite_number_team": None,
    "utm_visual_inspection_team": None,
    "safety_lead": None,
    "hole_watchman": None,
    "document_reporter": None,
    "api_inspector": None,
}

# Source: PTT TOR SAP PR 1121000906 Rev.3 (§5.1, §11, §12, §13.1, §14) and cross-checked against
# BCP AIMS bid workbook's own buffer rates. Defaults only — a specific TOR's stated value wins.
RECURRING_COMMERCIAL_DEFAULTS = {
    "performance_bond_pct": 0.10,
    "liquidated_damages_pct_per_day": 0.001,
    "defects_warranty_days": 365,
    "bid_validity_days": 90,
    "advance_payment_pct": 0.0,
}


def lookup_lab_price(test_key: str) -> dict | None:
    return LAB_PRICE_LIST_2025.get(test_key)


def lookup_labor_rate(role_key: str) -> float | None:
    if role_key in LABOR_DAY_RATES_THB:
        return LABOR_DAY_RATES_THB[role_key]
    if role_key in NDT_FIELD_TEAM_DAY_RATES_THB:
        return NDT_FIELD_TEAM_DAY_RATES_THB[role_key]  # may be None — not yet available
    return None
