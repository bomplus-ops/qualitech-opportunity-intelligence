"""Thin orchestrator wiring A1-A7 per references/stage-contract.md. No business logic lives here
beyond calling the right stage module in the right order — each stage's own module enforces its
own gate.
"""
from __future__ import annotations

from scripts import a1_intake, a2_strategy, a3_costing, a4_technical, a5_commercial, a6_qa_guard, a7_submission


def run_a1(handoff_payload: dict) -> dict:
    return a1_intake.intake(handoff_payload)


def run_a2_recommend(tender_case: dict, strategic_inputs: dict) -> str:
    return a2_strategy.recommend_go_no_go(tender_case, strategic_inputs)


def run_a2_confirm(tender_case: dict, human_confirmed_decision: str, conditions: list[str] | None = None) -> dict:
    return a2_strategy.confirm_bid_decision(tender_case, human_confirmed_decision, conditions)


def run_a3(tender_case: dict, line_items: list[dict], overhead_pct: float = 0.0, margin_pct: float = 0.0) -> dict:
    return a3_costing.build_cost(tender_case, line_items, overhead_pct, margin_pct)


def run_a4(tender_case: dict, requirements: list[dict]) -> dict:
    return a4_technical.build_compliance_matrix(tender_case, requirements)


def run_a5(tender_case: dict, costing: dict, technical: dict, **kwargs) -> dict:
    return a5_commercial.build_commercial_package(tender_case, costing, technical, **kwargs)


def run_a6(tender_case: dict, current_time=None) -> list[dict]:
    return a6_qa_guard.run_qa(tender_case, current_time)


def run_a7(tender_case: dict) -> dict:
    return a7_submission.assess_readiness(tender_case)
