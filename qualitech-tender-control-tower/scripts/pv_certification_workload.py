"""Bottom-up workload and cost model for statutory pressure-vessel design certification.

Built for PTT PR.1121000933 (994 vessels, Rayong Gas Separation Plant) but parameterised so the
same structure serves any "วุฒิวิศวกร certifies a vessel population" scope.

Why this module exists
----------------------
A lump-sum price per vessel hides the only thing that actually drives cost: *how much of the
ASME/API review chain still has to be executed for each vessel*, which depends entirely on which
source documents survive. A vessel with a complete MDR and a current inspection report is a 2-hour
desk verification. A vessel with no documents at all is a field re-rating under API 510 Section 8.
Pricing both at one blended rate is how a bidder either loses the job or wins it at a loss.

Every norm here is a per-vessel engineering task with a named code basis and an assigned role.
Nothing is a percentage of revenue.

Evidence discipline
-------------------
Each input carries an evidence label:

  CONFIRMED  - counted from a client document or an executed rate card
  ASSUMPTION - engineering judgment, stated so it can be challenged
  TBC        - depends on an open client answer; the model exposes the sensitivity instead of
               guessing a single number

Nothing in this module writes a bid price. It produces a cost basis; A5/A6 and a human decide the
price.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Evidence = Literal["CONFIRMED", "ASSUMPTION", "TBC"]

HOURS_PER_DAY = 8.0


# ---------------------------------------------------------------------------------------------
# 1. Document-completeness groups (the client's own BOQ classification)
# ---------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class DocumentGroup:
    """One row of the TOR price schedule, plus what the evidence profile means in code terms."""

    group_id: str
    qty: int
    evidence_profile: str
    certification_path: str
    evidence: Evidence = "CONFIRMED"


# Quantities are read off the TOR Attachment 1 price form; they sum to 994 and are the contractual
# evaluation denominator.
DOCUMENT_GROUPS: dict[str, DocumentGroup] = {
    "G1": DocumentGroup(
        "G1", 443,
        "Calculation + Drawing + MDR + Inspection all shown as available",
        "Path A - verify the existing design; no reconstruction expected",
    ),
    "G2": DocumentGroup(
        "G2", 56,
        "Partial Calculation/Drawing; MDR and inspection evidence available",
        "Path B - reconstruct the design calculation from MDR-derived inputs",
    ),
    "G3": DocumentGroup(
        "G3", 303,
        "Calculation + Drawing available; MDR and/or inspection evidence varies",
        "Path A on the design side; close the fabrication/in-service evidence gap",
    ),
    "G4": DocumentGroup(
        "G4", 154,
        "Multiple partial combinations; each vessel triaged individually",
        "Path B/C mix - per-vessel gap plan, field trigger where documents cannot close it",
    ),
    "G5": DocumentGroup(
        "G5", 38,
        "None of the four document categories available",
        "Path B+C from field measurement - effectively an API 510 Section 8 rerating",
    ),
}

TOTAL_VESSELS = sum(g.qty for g in DOCUMENT_GROUPS.values())


# ---------------------------------------------------------------------------------------------
# 2. Task library - what a Senior Professional Mechanical Engineer actually has to do
# ---------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Task:
    task_id: str
    name: str
    code_basis: str
    role: str


TASK_LIBRARY: dict[str, Task] = {
    "T1": Task(
        "T1", "Design-input reconciliation and master-register entry",
        "Nameplate vs data sheet vs drawing vs calculation: MAWP, MDMT, design temperature, "
        "material specification, corrosion allowance, joint efficiency",
        "document_engineer",
    ),
    "T2": Task(
        "T2", "Shell and head pressure-retaining thickness verification",
        "ASME VIII Div 1 UG-27(c) circumferential/longitudinal stress; UG-32 formed heads; "
        "allowable stress S from ASME II-D at design temperature",
        "engineer",
    ),
    "T3": Task(
        "T3", "Opening and nozzle reinforcement check (trigger-only)",
        "ASME VIII Div 1 UG-36 to UG-42 area replacement. PTT clarification of 21 Aug 2026 leaves "
        "coverage to the certifying engineer, so this is triggered, not blanket",
        "engineer",
    ),
    "T4": Task(
        "T4", "Support, saddle, skirt and leg check (trigger-only)",
        "Zick saddle analysis for horizontal vessels; skirt/leg check for vertical; supports the "
        "installation certification (D-05)",
        "engineer",
    ),
    "T5": Task(
        "T5", "Fabrication and MDR review",
        "ASME VIII Div 1 UG-90..UG-99 and UW-11/UW-12 (NDT extent must justify the joint "
        "efficiency claimed); ASME IX QW-201/QW-301/QW-484 for WPS/PQR and welder qualification "
        "range; ASME II material certification; UCS-56 PWHT record; UG-99 hydrotest record",
        "engineer",
    ),
    "T6": Task(
        "T6", "In-service integrity review",
        "API 510 Sections 5.5/5.6 (external and thickness inspection), API 574 CML selection, "
        "API 510 Section 7 corrosion rate and remaining-life calculation",
        "corrosion_engineer",
    ),
    "T7": Task(
        "T7", "Regulatory register and certification form production",
        "DLPW and DIW register formats, PV001 construction/installation forms, use-notification "
        "(deliverables D-01 to D-07)",
        "technical_writer",
    ),
    "T8": Task(
        "T8", "Independent technical review",
        "API 510 authorised inspector peer review of integrity conclusions and calculation inputs",
        "lead_engineer",
    ),
    "T9": Task(
        "T9", "QA/QC completeness and cross-document consistency check",
        "Identity, revision, and calculation-vs-drawing-vs-MDR-vs-form consistency before PE "
        "release",
        "qa_engineer",
    ),
    "T10": Task(
        "T10", "Professional review and statutory certification signature",
        "Senior Professional Mechanical Engineer judgment and signature; non-delegable",
        "senior_pe",
    ),
}


# ---------------------------------------------------------------------------------------------
# 3. Per-group norms
# ---------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class GroupNorms:
    """Hours per vessel for always-run tasks; probability for trigger-only tasks.

    Norms assume a validated calculation template and a trained team - they are production norms,
    not first-article norms. The one-off cost of building the templates is carried in
    PROJECT_FIXED_TASKS.
    """

    t1_register_h: float
    t2_calculation_h: float
    t3_nozzle_trigger: float
    t3_nozzle_h: float
    t4_support_trigger: float
    t4_support_h: float
    t5_mdr_h: float
    t6_integrity_h: float
    t7_forms_h: float
    t8_review_h: float
    t9_qa_h: float
    t10_pe_h: float
    evidence: Evidence = "ASSUMPTION"


# Judgment basis for each group is documented in
# references/pv-certification-workload-model.md. Summary of the reasoning:
#
#   G1  Everything is on paper and consistent. T2 is a re-run of an existing calculation against
#       its own stated inputs (0.5 h with a template). T5 is an indexed MDR read. PE signature is
#       short because the reviewer has already closed the file.
#   G2  MDR and inspection exist but the design calculation does not, so T2 becomes a
#       reconstruction from MDR-derived geometry and material - 2.5x the verification norm.
#   G3  Design side behaves like G1; the work moves into T5/T6 because the fabrication and/or
#       in-service evidence is what is missing. T5 doubles because a partial MDR costs more to
#       review than a complete one.
#   G4  Bespoke per vessel: no single path applies, so both the reconstruction norm and the
#       higher trigger rates apply, plus more reviewer and QA time to keep the triage auditable.
#   G5  Nothing on paper. T2 is a full reconstruction from measured geometry. T5 cannot be a
#       fabrication review at all - there is no MDR - so the hours go into building a documented
#       gap dossier and exception register instead. PE time is an order of magnitude above G1
#       because the engineer is effectively rerating the vessel on personal liability.
GROUP_NORMS: dict[str, GroupNorms] = {
    "G1": GroupNorms(0.25, 0.50, 0.15, 1.5, 0.05, 2.0, 0.75, 0.50, 0.40, 0.30, 0.20, 0.20),
    "G2": GroupNorms(0.25, 1.25, 0.35, 1.5, 0.15, 2.0, 0.75, 0.50, 0.40, 0.50, 0.20, 0.50),
    "G3": GroupNorms(0.25, 0.50, 0.15, 1.5, 0.08, 2.0, 1.50, 0.75, 0.40, 0.40, 0.20, 0.25),
    "G4": GroupNorms(0.25, 1.25, 0.30, 1.5, 0.20, 2.0, 1.50, 0.75, 0.40, 0.55, 0.25, 0.50),
    "G5": GroupNorms(0.25, 2.50, 0.60, 1.5, 0.40, 2.0, 1.00, 0.75, 0.40, 0.90, 0.30, 1.50),
}

# A share of Group 1 will not survive verification - typically the calculation claims a joint
# efficiency the MDR's NDT extent does not support (UW-12), or the nameplate conflicts with the
# data sheet. Those vessels drop into a G2-style reconstruction mid-project. Budgeting zero for
# this is the most common way a document-verification scope overruns.
G1_VERIFICATION_ESCAPE_RATE = 0.08  # ASSUMPTION
G1_ESCAPE_EXTRA_ENGINEER_H = 0.75   # difference between G2 and G1 calculation norm
G1_ESCAPE_EXTRA_PE_H = 0.30

# --- Repeat-design lever -----------------------------------------------------------------------
# The bid deck identifies 366 of the 994 vessels as repeats of an existing design. A repeat is not
# a second calculation: the family leader gets a full calculation and every follower gets a delta
# check confirming that geometry, material, design conditions and corrosion allowance match the
# leader. Only the design tasks benefit - each follower still has its own MDR, its own thickness
# history and its own statutory forms, so T5, T6 and T7 are unaffected.
#
# This is the largest engineering-led cost reduction available on the scope, and it only works if
# the family map is built during the source-freeze week, before mass production starts.
REPEAT_DESIGN_VESSELS = 366        # CONFIRMED - bid deck
AVG_REPEAT_FAMILY_SIZE = 3.0       # ASSUMPTION
REPEAT_FOLLOWER_FACTORS: dict[str, float] = {
    "t2_calculation": 0.30,  # delta check instead of a full calculation
    "t3_trigger": 0.25,      # reinforcement already assessed on the family leader
    "t4_trigger": 0.25,      # support arrangement already assessed on the family leader
    "t10_pe": 0.70,          # PE reviews the family basis once, then confirms each delta
}


def repeat_follower_share() -> float:
    """Fraction of the whole population that is a repeat *follower* rather than a family leader."""
    followers = REPEAT_DESIGN_VESSELS * (1.0 - 1.0 / AVG_REPEAT_FAMILY_SIZE)
    return followers / TOTAL_VESSELS


# One-off project tasks that are not per-vessel.
PROJECT_FIXED_TASKS: dict[str, tuple[str, float, str]] = {
    # key: (description, hours, role)
    "calculation_basis": (
        "Calculation Basis and Certification Acceptance Matrix - the document that fixes minimum "
        "evidence, code basis, calculation coverage and expansion triggers before mass production",
        40.0, "senior_pe",
    ),
    "pe_governance": (
        "Batch hold-point reviews, client technical meetings, RFI adjudication, exception-register "
        "rulings",
        60.0, "senior_pe",
    ),
    "template_build": (
        "Build and validate the calculation templates, register schema, form templates and QA "
        "checklists against a first-article sample",
        80.0, "lead_engineer",
    ),
    "qa_system": (
        "Batch QA sampling plan, cross-document audit procedure, final 994-item reconciliation",
        60.0, "qa_engineer",
    ),
    # Added when the model was migrated into Qualitech's chart of accounts, which has a standing
    # "Supervisor + Admin" cost category. Filling that category exposed that neither project
    # management nor document control had been costed anywhere - on a 994-item register with
    # revision control, transmittals and an RFI log, that is not an overhead rounding error.
    "project_management": (
        "Client coordination, integrated schedule, manpower loading, risk and change control, "
        "delivery accountability - 60% allocation over the 65 working days",
        312.0, "project_manager",
    ),
    "document_control": (
        "994-item register, revision control, transmittal log, RFI log, dossier index and final "
        "electronic package - full time for the contract",
        520.0, "admin",
    ),
}


# ---------------------------------------------------------------------------------------------
# 4. Field population - counted, not assumed
# ---------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class FieldPopulation:
    """Counted from the client data-gap workbook, one row per unique Plant + Equipment No.

    Source: "PTT Data / Photo Request List - Unique Equipment - PR 1121000933.xlsx", the register
    Qualitech sent to PTT on 24 Aug 2026. 410 rows.
    """

    total: int = 410                    # CONFIRMED
    missing_inspection_only: int = 359  # CONFIRMED - needs thickness/UT data
    missing_both: int = 40              # CONFIRMED - needs UT *and* dimensional capture
    missing_drawing_only: int = 11      # CONFIRMED - dimensional/nameplate capture only, no UT
    insulated: int = 190                # CONFIRMED
    not_insulated: int = 209            # CONFIRMED
    insulation_not_stated: int = 11     # CONFIRMED - all of them are drawing-only cases
    # Insulated split by service, used only for the insulation-cost sensitivity. Hot-service
    # plants (GPPP 99, ESP 14, TANK FARM 3) reinstate with mineral wool and a metal jacket; the
    # gas-separation trains (GSP#1 3, GSP#2 2, GSP#3 6, GSP#5 24, GSP#6 39) run cold/cryogenic
    # service where the vapour barrier has to be rebuilt, which costs materially more.
    insulated_hot_service: int = 116    # ASSUMPTION on service, CONFIRMED on plant counts
    insulated_cold_service: int = 74    # ASSUMPTION on service, CONFIRMED on plant counts
    evidence: Evidence = "CONFIRMED"

    @property
    def ut_required(self) -> int:
        """Vessels whose gap can only be closed by taking thickness readings on the vessel."""
        return self.missing_inspection_only + self.missing_both

    @property
    def dimensional_capture_required(self) -> int:
        """Vessels needing geometry/nameplate capture because the drawing is missing."""
        return self.missing_drawing_only + self.missing_both


FIELD = FieldPopulation()


# ---------------------------------------------------------------------------------------------
# 5. Field productivity and access
# ---------------------------------------------------------------------------------------------

# Vessels completed per 3-person team per working day. An insulated vessel is slower because the
# team has to wait on, then work around, the insulation contractor's windows.
PRODUCTIVITY_VESSELS_PER_TEAM_DAY: dict[str, float] = {
    "uninsulated_ut": 7.0,        # ASSUMPTION
    "insulated_ut": 3.5,          # ASSUMPTION
    "dimensional_only": 10.0,     # ASSUMPTION
}

# Non-productive time: PTT induction, daily PTW/JSEA, gate and escort waiting, weather, standby on
# operations. In an operating gas plant with no shutdown allowed this is not optional overhead.
FIELD_NONPRODUCTIVE_UPLIFT = 0.15  # ASSUMPTION

# A 3-person crew is one qualified thickness inspector, one assistant and one data/photo recorder.
# The single flat "900 THB/person-day" figure in the earlier cost sheet is a helper rate; it does
# not buy a qualified UT Level II inspector anywhere in Rayong.
FIELD_CREW_DAY_RATES_THB: dict[str, float] = {
    "ut_inspector_level_ii": 2200.0,   # ASSUMPTION - market rate, not yet from a signed rate card
    "inspection_assistant": 900.0,     # CONFIRMED - matches the rate already in the cost sheet
    "field_data_recorder": 1300.0,     # ASSUMPTION
}
FIELD_CREW_SIZE = 3
FIELD_TEAMS = 3

FIELD_SUPERVISOR_DAY_RATE_THB = 3500.0  # ASSUMPTION
VEHICLE_DAY_RATE_THB = 800.0            # CONFIRMED - reconciles to the 78,743 travel line

# Insulation removal and reinstatement, per vessel, covering 4-6 inspection windows.
INSULATION_UNIT_COST_THB: dict[str, float] = {
    "blended": 5500.0,       # ASSUMPTION
    "hot_service": 4800.0,   # ASSUMPTION
    "cold_service": 7200.0,  # ASSUMPTION - vapour barrier reinstatement
}

# Access. The BOQ records insulation status but not elevation - PTT has been asked for platform and
# access photographs and has not answered, so incidence is TBC and the model reports a band.
ACCESS_INCIDENCE_CASES: dict[str, float] = {
    "low": 0.20, "base": 0.30, "high": 0.40,  # TBC
}
ACCESS_UNIT_COST_THB: dict[str, float] = {
    "mobile_tower_or_lift": 7500.0,   # ASSUMPTION
    "erected_scaffold": 22000.0,      # ASSUMPTION
}
# Share of access cases reachable by mobile tower or boom lift rather than erected scaffold. This
# is the single largest controllable cost lever in the field scope.
MOBILE_ACCESS_SHARE_DEFAULT = 0.60  # ASSUMPTION

BOOM_LIFT_MONTHLY_HIRE_THB = 40000.0  # ASSUMPTION
BOOM_LIFT_UNITS = 2
BOOM_LIFT_MONTHS = 2

# Material identification. Without a material specification there is no allowable stress to take
# from ASME II-D, so a Group 5 vessel cannot be calculated at all until the material is bounded.
PMI_UNIT_COST_THB = 1200.0            # ASSUMPTION - two XRF points per vessel
PMI_INSTRUMENT_HIRE_THB = 25000.0     # ASSUMPTION
PMI_G4_SHARE = 0.20                   # ASSUMPTION - share of G4 with unknown material


# ---------------------------------------------------------------------------------------------
# 6. Rates for desk roles
# ---------------------------------------------------------------------------------------------

# Two rate bases, and they must not be confused.
#
# SELL is the rate card in scripts/rate_card.py - what Qualitech charges a client for a day of that
# role. It already contains overhead and margin. Costing a bid with sell rates prices the margin
# twice and produces a cost figure roughly three times the truth.
#
# INTERNAL_COST is loaded payroll cost: salary, statutory contributions, benefits and non-billable
# time, divided over ~240 working days a year. This is the correct input to a cost build.
DESK_ROLE_SELL_DAY_RATES_THB: dict[str, float] = {
    "project_manager": 13000.0,     # CONFIRMED - rate_card.py
    "lead_engineer": 12000.0,       # CONFIRMED
    "corrosion_engineer": 11500.0,  # CONFIRMED
    "engineer": 9000.0,             # CONFIRMED
    "qa_engineer": 10000.0,         # CONFIRMED
    "technical_writer": 6500.0,     # CONFIRMED
    "document_engineer": 6500.0,    # CONFIRMED - same rate as technical_writer
    "admin": 4500.0,                # CONFIRMED
}

# Loaded cost of an existing salaried employee. ASSUMPTION throughout - these need replacing with
# Qualitech's actual payroll loading before the figure leaves the building.
DESK_ROLE_INTERNAL_COST_DAY_RATES_THB: dict[str, float] = {
    "project_manager": 5400.0,      # ASSUMPTION - ~80,000 THB/month loaded
    "lead_engineer": 4725.0,        # ASSUMPTION - ~70,000 THB/month loaded
    "corrosion_engineer": 4050.0,   # ASSUMPTION - ~60,000 THB/month loaded (API 510 holder)
    "engineer": 2835.0,             # ASSUMPTION - ~42,000 THB/month loaded
    "qa_engineer": 3040.0,          # ASSUMPTION - ~45,000 THB/month loaded
    "technical_writer": 1890.0,     # ASSUMPTION - ~28,000 THB/month loaded
    "document_engineer": 1890.0,    # ASSUMPTION
    "admin": 1350.0,                # ASSUMPTION - ~20,000 THB/month loaded
}

# Contract-hire day rates for engineers brought in for the campaign. The desk workload is far
# larger than PIS-A's spare capacity, so part of it is marginal hire at market rates, not free
# payroll time. See capacity_check().
DESK_ROLE_CONTRACT_HIRE_DAY_RATES_THB: dict[str, float] = {
    "lead_engineer": 7500.0,        # ASSUMPTION
    "corrosion_engineer": 6500.0,   # ASSUMPTION
    "engineer": 4500.0,             # ASSUMPTION
    "qa_engineer": 4800.0,          # ASSUMPTION
    "technical_writer": 2800.0,     # ASSUMPTION
    "document_engineer": 2800.0,    # ASSUMPTION
    "project_manager": 8000.0,      # ASSUMPTION
    "admin": 1800.0,                # ASSUMPTION
}

# Share of the desk workload delivered by contract hire rather than existing payroll.
CONTRACT_HIRE_SHARE = 0.40  # ASSUMPTION - see capacity_check()

# Engineers PIS-A can realistically dedicate to this contract full-time for its duration.
PIS_A_DEDICATED_ENGINEER_FTE = 5.0  # TBC - PIS-A must confirm the named roster

# The Senior Professional Engineer is engaged on a fee structure, not a day rate, because the
# signature is a personal statutory liability rather than a labour input. Structure below is the
# one already agreed internally.
PE_FEE_STRUCTURE_THB: dict[str, float] = {
    "engagement_base": 200000.0,       # CONFIRMED - subcontract base in the cost sheet
    "per_vessel_certification": 1000.0,  # CONFIRMED - 994 x 1,000
    "resident_day_rate": 2000.0,       # CONFIRMED
    "resident_days": 60.0,             # CONFIRMED
    "backup_pe_allowance": 620000.0,   # TBC - proposed, not yet accepted by the Lead PE
}

PROJECT_CALENDAR_DAYS = 90
PROJECT_WORKING_DAYS = 65  # ASSUMPTION - 90 calendar days net of weekends and holidays


def role_hourly_rate(role: str, basis: str = "blended_cost") -> float | None:
    """Cost per hour for a desk role, or None when no rate exists for that basis.

    basis:
      "internal_cost"  loaded payroll cost of existing staff
      "contract_hire"  market rate for engineers brought in for the campaign
      "blended_cost"   the mix actually planned - the correct input to a cost build
      "sell"           the client-facing rate card; never use this as a cost

    Returns None rather than zero so a missing rate surfaces as a gap instead of quietly pricing
    the work at nothing.
    """
    if basis == "sell":
        day = DESK_ROLE_SELL_DAY_RATES_THB.get(role)
    elif basis == "internal_cost":
        day = DESK_ROLE_INTERNAL_COST_DAY_RATES_THB.get(role)
    elif basis == "contract_hire":
        day = DESK_ROLE_CONTRACT_HIRE_DAY_RATES_THB.get(role)
    elif basis == "blended_cost":
        internal = DESK_ROLE_INTERNAL_COST_DAY_RATES_THB.get(role)
        hire = DESK_ROLE_CONTRACT_HIRE_DAY_RATES_THB.get(role)
        if internal is None or hire is None:
            return None
        day = internal * (1 - CONTRACT_HIRE_SHARE) + hire * CONTRACT_HIRE_SHARE
    else:
        raise ValueError(f"unknown rate basis: {basis!r}")
    return None if day is None else day / HOURS_PER_DAY


# ---------------------------------------------------------------------------------------------
# 7. Engineering workload
# ---------------------------------------------------------------------------------------------

def group_hours(group_id: str, *, apply_repeat_lever: bool = True) -> dict[str, float]:
    """Hours by role for one document group, excluding the PE signature."""
    group = DOCUMENT_GROUPS[group_id]
    n = group.qty
    norms = GROUP_NORMS[group_id]

    # Repeat families are assumed to occur pro-rata across the groups. Leaders carry the full
    # design norm; followers carry the reduced one.
    fs = repeat_follower_share() if apply_repeat_lever else 0.0
    f = REPEAT_FOLLOWER_FACTORS
    n_follow, n_lead = n * fs, n * (1.0 - fs)

    by_role: dict[str, float] = {}

    def add(role: str, hours: float) -> None:
        by_role[role] = by_role.get(role, 0.0) + hours

    add("document_engineer", n * norms.t1_register_h)
    add("engineer", (n_lead + n_follow * f["t2_calculation"]) * norms.t2_calculation_h)
    add(
        "engineer",
        (n_lead + n_follow * f["t3_trigger"]) * norms.t3_nozzle_trigger * norms.t3_nozzle_h,
    )
    add(
        "engineer",
        (n_lead + n_follow * f["t4_trigger"]) * norms.t4_support_trigger * norms.t4_support_h,
    )
    add("engineer", n * norms.t5_mdr_h)
    add("corrosion_engineer", n * norms.t6_integrity_h)
    add("technical_writer", n * norms.t7_forms_h)
    add("lead_engineer", n * norms.t8_review_h)
    add("qa_engineer", n * norms.t9_qa_h)

    if group_id == "G1":
        escaped = n * G1_VERIFICATION_ESCAPE_RATE
        add("engineer", escaped * G1_ESCAPE_EXTRA_ENGINEER_H)

    return by_role


def pe_hours(*, apply_repeat_lever: bool = True) -> dict[str, float]:
    """Senior PE hours: per-vessel signature review plus the non-delegable fixed tasks."""
    fs = repeat_follower_share() if apply_repeat_lever else 0.0
    ff = REPEAT_FOLLOWER_FACTORS["t10_pe"]
    per_group = {
        gid: DOCUMENT_GROUPS[gid].qty * (1 - fs + fs * ff) * GROUP_NORMS[gid].t10_pe_h
        for gid in DOCUMENT_GROUPS
    }
    per_group["G1_escape"] = (
        DOCUMENT_GROUPS["G1"].qty * G1_VERIFICATION_ESCAPE_RATE * G1_ESCAPE_EXTRA_PE_H
    )
    fixed = sum(
        hours for _, hours, role in PROJECT_FIXED_TASKS.values() if role == "senior_pe"
    )
    per_group["fixed_tasks"] = fixed
    per_group["total"] = sum(per_group.values())
    per_group["days_at_8h"] = per_group["total"] / HOURS_PER_DAY
    return per_group


def engineering_workload() -> dict:
    """Total desk workload across all five groups plus the one-off project tasks."""
    by_group = {gid: group_hours(gid) for gid in DOCUMENT_GROUPS}

    totals: dict[str, float] = {}
    for roles in by_group.values():
        for role, hours in roles.items():
            totals[role] = totals.get(role, 0.0) + hours

    fixed_by_role: dict[str, float] = {}
    for _, hours, role in PROJECT_FIXED_TASKS.values():
        if role == "senior_pe":
            continue  # counted in pe_hours()
        fixed_by_role[role] = fixed_by_role.get(role, 0.0) + hours
        totals[role] = totals.get(role, 0.0) + hours

    return {
        "by_group": by_group,
        "fixed_by_role": fixed_by_role,
        "total_hours_by_role": totals,
        "total_hours": sum(totals.values()),
        "total_man_days": sum(totals.values()) / HOURS_PER_DAY,
    }


def engineering_cost(basis: str = "blended_cost") -> dict:
    """Cost the desk workload. Any role without a rate is reported, never zero-filled."""
    workload = engineering_workload()
    lines: dict[str, dict[str, float]] = {}
    unpriced: list[str] = []
    total = 0.0

    for role, hours in sorted(workload["total_hours_by_role"].items()):
        rate = role_hourly_rate(role, basis)
        if rate is None:
            unpriced.append(role)
            continue
        cost = hours * rate
        lines[role] = {"hours": hours, "hourly_rate": rate, "cost_thb": cost}
        total += cost

    return {
        "basis": basis,
        "lines": lines,
        "unpriced_roles": unpriced,
        "total_thb": total,
        "total_hours": workload["total_hours"],
    }


def capacity_check() -> dict:
    """Can PIS-A actually staff this, or is part of the workload marginal hire?

    The answer decides which rate basis is correct. If the whole desk workload fits inside spare
    payroll capacity, internal cost applies. It does not fit here, which is why the default cost
    basis is blended.
    """
    workload = engineering_workload()
    required_fte = workload["total_man_days"] / PROJECT_WORKING_DAYS
    shortfall = max(0.0, required_fte - PIS_A_DEDICATED_ENGINEER_FTE)
    return {
        "total_man_days": workload["total_man_days"],
        "project_working_days": PROJECT_WORKING_DAYS,
        "required_fte": required_fte,
        "available_fte": PIS_A_DEDICATED_ENGINEER_FTE,
        "shortfall_fte": shortfall,
        "implied_contract_hire_share": shortfall / required_fte if required_fte else 0.0,
        "assumed_contract_hire_share": CONTRACT_HIRE_SHARE,
        "evidence": "TBC",
    }


def pe_cost() -> dict:
    """Cost the PE engagement and check it against the bottom-up hour requirement."""
    fee = PE_FEE_STRUCTURE_THB
    base = (
        fee["engagement_base"]
        + fee["per_vessel_certification"] * TOTAL_VESSELS
        + fee["resident_day_rate"] * fee["resident_days"]
    )
    hours = pe_hours()
    implied_day_rate = base / hours["days_at_8h"] if hours["days_at_8h"] else None
    return {
        "base_thb": base,
        "backup_allowance_thb": fee["backup_pe_allowance"],
        "total_with_backup_thb": base + fee["backup_pe_allowance"],
        "required_pe_hours": hours["total"],
        "required_pe_days": hours["days_at_8h"],
        "implied_day_rate_thb": implied_day_rate,
        "utilisation_vs_working_days": hours["days_at_8h"] / PROJECT_WORKING_DAYS,
    }


# ---------------------------------------------------------------------------------------------
# 8. Field workload
# ---------------------------------------------------------------------------------------------

def field_plan(population: FieldPopulation = FIELD) -> dict:
    """Team-days, crew cost and duration for the field campaign, from the counted population."""
    p = PRODUCTIVITY_VESSELS_PER_TEAM_DAY

    # Every UT vessel is either insulated or not; the 11 "not stated" rows are all drawing-only
    # cases, which take photographs and dimensions rather than thickness readings.
    insulated_ut = population.insulated
    uninsulated_ut = population.ut_required - insulated_ut
    dimensional_only = population.missing_drawing_only

    productive = (
        insulated_ut / p["insulated_ut"]
        + uninsulated_ut / p["uninsulated_ut"]
        + dimensional_only / p["dimensional_only"]
    )
    team_days = productive * (1 + FIELD_NONPRODUCTIVE_UPLIFT)
    crew_day_rate = sum(FIELD_CREW_DAY_RATES_THB.values())
    duration_working_days = team_days / FIELD_TEAMS

    return {
        "insulated_ut_vessels": insulated_ut,
        "uninsulated_ut_vessels": uninsulated_ut,
        "dimensional_only_vessels": dimensional_only,
        "productive_team_days": productive,
        "team_days_with_uplift": team_days,
        "person_days": team_days * FIELD_CREW_SIZE,
        "crew_day_rate_thb": crew_day_rate,
        "crew_cost_thb": team_days * crew_day_rate,
        "duration_working_days": duration_working_days,
        "fits_in_project_window": duration_working_days <= PROJECT_WORKING_DAYS,
    }


def insulation_cost(population: FieldPopulation = FIELD, *, split_by_service: bool = False) -> dict:
    """Insulation removal and reinstatement. Population is counted, not an incidence guess."""
    if split_by_service:
        hot = population.insulated_hot_service * INSULATION_UNIT_COST_THB["hot_service"]
        cold = population.insulated_cold_service * INSULATION_UNIT_COST_THB["cold_service"]
        return {
            "method": "service_split",
            "hot_service_vessels": population.insulated_hot_service,
            "cold_service_vessels": population.insulated_cold_service,
            "cost_thb": hot + cold,
            "evidence": "ASSUMPTION",
        }
    return {
        "method": "blended",
        "vessels": population.insulated,
        "unit_cost_thb": INSULATION_UNIT_COST_THB["blended"],
        "cost_thb": population.insulated * INSULATION_UNIT_COST_THB["blended"],
        "evidence": "ASSUMPTION",
    }


def access_cost(
    case: str = "base",
    *,
    population: FieldPopulation = FIELD,
    mobile_share: float = MOBILE_ACCESS_SHARE_DEFAULT,
    include_boom_lifts: bool = True,
) -> dict:
    """Scaffold and elevated-access cost.

    Incidence is TBC: the client data-gap workbook records insulation but not elevation, and PTT
    has not yet returned the platform/access photographs that were requested. Call this for each
    case in ACCESS_INCIDENCE_CASES and price the band, not a point.
    """
    incidence = ACCESS_INCIDENCE_CASES[case]
    at_risk = population.ut_required
    access_vessels = at_risk * incidence

    blended_unit = (
        mobile_share * ACCESS_UNIT_COST_THB["mobile_tower_or_lift"]
        + (1 - mobile_share) * ACCESS_UNIT_COST_THB["erected_scaffold"]
    )
    vessel_cost = access_vessels * blended_unit
    lift_hire = (
        BOOM_LIFT_MONTHLY_HIRE_THB * BOOM_LIFT_UNITS * BOOM_LIFT_MONTHS
        if include_boom_lifts else 0.0
    )
    return {
        "case": case,
        "incidence": incidence,
        "population_at_risk": at_risk,
        "access_vessels": access_vessels,
        "mobile_share": mobile_share,
        "blended_unit_cost_thb": blended_unit,
        "vessel_access_cost_thb": vessel_cost,
        "boom_lift_hire_thb": lift_hire,
        "cost_thb": vessel_cost + lift_hire,
        "evidence": "TBC",
    }


def pmi_cost() -> dict:
    """Positive material identification where the material specification is unrecoverable."""
    g5 = DOCUMENT_GROUPS["G5"].qty
    g4 = DOCUMENT_GROUPS["G4"].qty * PMI_G4_SHARE
    vessels = g5 + g4
    return {
        "vessels": vessels,
        "unit_cost_thb": PMI_UNIT_COST_THB,
        "instrument_hire_thb": PMI_INSTRUMENT_HIRE_THB,
        "cost_thb": vessels * PMI_UNIT_COST_THB + PMI_INSTRUMENT_HIRE_THB,
        "limitation": (
            "XRF establishes chemistry, not an ASME material specification. Where the original "
            "specification cannot be recovered the certifying engineer must assign a conservative "
            "allowable stress, which can reduce the calculated MAWP below the nameplate value and "
            "turn the vessel into a rerating case under API 510 Section 8."
        ),
        "evidence": "ASSUMPTION",
    }


def field_support_cost(plan: dict | None = None) -> dict:
    """Supervision, vehicles and equipment for the field campaign."""
    plan = plan or field_plan()
    duration = plan["duration_working_days"]
    supervision = duration * FIELD_SUPERVISOR_DAY_RATE_THB
    vehicles = duration * FIELD_TEAMS * VEHICLE_DAY_RATE_THB
    return {
        "duration_working_days": duration,
        "supervision_thb": supervision,
        "vehicle_and_travel_thb": vehicles,
        "cost_thb": supervision + vehicles,
        "evidence": "ASSUMPTION",
    }


# ---------------------------------------------------------------------------------------------
# 9. Assembled cost basis
# ---------------------------------------------------------------------------------------------

# Burden rates carried forward from the controlled costing workbook.
BURDEN: dict[str, float] = {
    "overhead_pct": 0.08,
    "risk_contingency_pct": 0.05,
    "working_capital_pct": 0.015,
}


def cost_basis(
    access_case: str = "base",
    *,
    equipment_ppe_thb: float = 137030.0,
    engineering_software_thb: float = 124750.0,
    include_backup_pe: bool = True,
) -> dict:
    """Full bottom-up direct cost and burdened base cost.

    equipment_ppe_thb and engineering_software_thb are carried from the controlled costing
    workbook; both are CONFIRMED non-labour allowances.
    """
    eng = engineering_cost()
    pe = pe_cost()
    plan = field_plan()
    ins = insulation_cost()
    acc = access_cost(access_case)
    pmi = pmi_cost()
    support = field_support_cost(plan)

    direct_lines = {
        "engineering_desk_labour": eng["total_thb"],
        "senior_pe_engagement": pe["total_with_backup_thb"] if include_backup_pe else pe["base_thb"],
        "field_crew": plan["crew_cost_thb"],
        "field_supervision_and_travel": support["cost_thb"],
        "insulation_removal_reinstatement": ins["cost_thb"],
        "access_scaffold_and_lifts": acc["cost_thb"],
        "material_identification": pmi["cost_thb"],
        "field_equipment_and_ppe": equipment_ppe_thb,
        "engineering_software_and_report_production": engineering_software_thb,
    }
    direct = sum(direct_lines.values())

    overhead = direct * BURDEN["overhead_pct"]
    risk = direct * BURDEN["risk_contingency_pct"]
    finance = direct * BURDEN["working_capital_pct"]
    base = direct + overhead + risk + finance

    return {
        "direct_lines_thb": direct_lines,
        "direct_cost_thb": direct,
        "overhead_thb": overhead,
        "risk_contingency_thb": risk,
        "working_capital_thb": finance,
        "base_cost_thb": base,
        "base_cost_per_vessel_thb": base / TOTAL_VESSELS,
        "access_case": access_case,
        "components": {
            "engineering": eng, "pe": pe, "field_plan": plan, "insulation": ins,
            "access": acc, "pmi": pmi, "field_support": support,
        },
    }


def margin_at_price(price_excl_vat_thb: float, access_case: str = "base") -> dict:
    """Gross margin a given price would earn against the bottom-up base cost.

    This tests a price; it does not set one. A5 assembles the commercial package and a human
    approves the number that actually goes in the envelope.
    """
    base = cost_basis(access_case)["base_cost_thb"]
    profit = price_excl_vat_thb - base
    return {
        "price_excl_vat_thb": price_excl_vat_thb,
        "base_cost_thb": base,
        "profit_thb": profit,
        "gp_pct": profit / price_excl_vat_thb if price_excl_vat_thb else None,
        "covers_cost": profit >= 0,
        "access_case": access_case,
    }


def price_for_gp(gp_pct: float, access_case: str = "base") -> float:
    """Price excluding VAT that yields a target gross margin on the bottom-up base cost."""
    if not 0 <= gp_pct < 1:
        raise ValueError("gp_pct must be in [0, 1)")
    return cost_basis(access_case)["base_cost_thb"] / (1 - gp_pct)


def access_sensitivity() -> dict[str, dict]:
    """Base cost across the three access cases - the band the price has to survive."""
    return {case: cost_basis(case) for case in ACCESS_INCIDENCE_CASES}


def group_unit_cost() -> dict[str, dict]:
    """Direct cost attributable to each group, for the TOR Attachment 1 unit-price allocation.

    Desk labour and PE time are attributed by group. Field cost is a shared campaign cost and is
    allocated across the groups that generate field visits, in proportion to each group's share of
    the data-gap population. That allocation is an internal device: the tender is evaluated on the
    total of all five groups, not on any single unit price.
    """
    eng_by_group = {gid: group_hours(gid) for gid in DOCUMENT_GROUPS}
    per_group: dict[str, dict] = {}

    for gid, roles in eng_by_group.items():
        desk = 0.0
        for role, hours in roles.items():
            rate = role_hourly_rate(role, "blended_cost")
            if rate is not None:
                desk += hours * rate
        pe_h = DOCUMENT_GROUPS[gid].qty * GROUP_NORMS[gid].t10_pe_h
        per_group[gid] = {
            "qty": DOCUMENT_GROUPS[gid].qty,
            "desk_labour_thb": desk,
            "pe_hours": pe_h,
        }

    total_pe_h = sum(v["pe_hours"] for v in per_group.values())
    pe_pool = pe_cost()["total_with_backup_thb"]
    for v in per_group.values():
        v["pe_cost_thb"] = pe_pool * (v["pe_hours"] / total_pe_h) if total_pe_h else 0.0

    # Field visits arise where documents cannot close the gap. Group 1 is document-complete and
    # generates no planned field visit; the remaining 551 vessels carry the 410 data-gap cases.
    gap_qty = {gid: DOCUMENT_GROUPS[gid].qty for gid in ("G2", "G3", "G4", "G5")}
    gap_total = sum(gap_qty.values())
    basis = cost_basis()
    field_pool = (
        basis["direct_lines_thb"]["field_crew"]
        + basis["direct_lines_thb"]["field_supervision_and_travel"]
        + basis["direct_lines_thb"]["insulation_removal_reinstatement"]
        + basis["direct_lines_thb"]["access_scaffold_and_lifts"]
        + basis["direct_lines_thb"]["material_identification"]
        + basis["direct_lines_thb"]["field_equipment_and_ppe"]
    )
    for gid, v in per_group.items():
        share = (gap_qty.get(gid, 0) / gap_total) if gap_total else 0.0
        v["field_cost_thb"] = field_pool * share
        v["direct_cost_thb"] = v["desk_labour_thb"] + v["pe_cost_thb"] + v["field_cost_thb"]
        v["direct_cost_per_vessel_thb"] = v["direct_cost_thb"] / v["qty"]

    return per_group
