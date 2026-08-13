"""Deterministic extraction of governed numeric requirement patterns from real Qualitech/PTT TOR
text. Patterns were built and verified against an actual PTT TOR (SAP PR No. 1121000906, Water
Spray System, Sphere Tank, Tank Farm, Rev.3) — see references/tor-requirement-patterns.md.

Handles a real, observed PDF-extraction hazard: Thai tone marks and vowel signs get displaced by
roughly one character position in the source text layer. Both the search text and the patterns
are normalized by stripping whitespace and the displaced diacritic characters before matching, so
matching relies on the stable consonant/digit skeleton rather than exact clean-text phrases.
"""
from __future__ import annotations

import re

# Whitespace + Thai tone marks (U+0E48-E4B) + vowel signs that get displaced (U+0E31, U+0E34-E3A,
# U+0E47-E4E) — stripped from both text and patterns before matching.
_STRIP_RE = re.compile(r"[\sัิ-ฺ็-๎]+")


def _normalize(text: str) -> str:
    return _STRIP_RE.sub("", text)


def _to_number(s: str) -> float:
    return float(s.replace(",", ""))


def extract_registered_capital_minimum(text: str) -> dict | None:
    normalized = _normalize(text)
    m = re.search(r"ทนจดทะเบยนไมตากวา(\d[\d,]*)ลานบาท", normalized)
    if not m:
        return None
    return {
        "requirement": "minimum_registered_capital",
        "value_thb": _to_number(m.group(1)) * 1_000_000,
        "confidence": "high",
    }


def extract_project_experience_thresholds(text: str) -> list[dict]:
    normalized = _normalize(text)
    results = []
    for m in re.finditer(r"ผลงานอยางนอย1สญญาทมมลคาไมนอยกวา(\d[\d,]*)บาท", normalized):
        results.append({
            "requirement": "minimum_project_experience_value",
            "value_thb": _to_number(m.group(1)),
            "confidence": "high",
        })
    return results


def extract_bid_validity_days(text: str) -> dict | None:
    normalized = _normalize(text)
    m = re.search(r"ยนราคาไมนอยกวา(\d+)วน", normalized)
    if not m:
        return None
    return {"requirement": "bid_validity_days", "value_days": int(m.group(1)), "confidence": "high"}


def extract_performance_bond_pct(text: str) -> dict | None:
    normalized = _normalize(text)
    m = re.search(r"อตรารอยละ(\d+(?:\.\d+)?)ของสญญา", normalized, re.DOTALL)
    if not m:
        return None
    return {"requirement": "performance_bond_pct", "value_pct": float(m.group(1)), "confidence": "high"}


def extract_liquidated_damages_rate(text: str) -> dict | None:
    normalized = _normalize(text)
    m = re.search(r"คาปรบ.{0,20}อตรารอยละ(\d+(?:\.\d+)?)ตอวน", normalized, re.DOTALL)
    if not m:
        return None
    return {
        "requirement": "liquidated_damages_pct_per_day",
        "value_pct_per_day": float(m.group(1)),
        "confidence": "high",
    }


def extract_warranty_days(text: str) -> dict | None:
    normalized = _normalize(text)
    m = re.search(
        r"รบประกนความชารดบกพรองของงานจางทเกดขนภายในระยะเวลาไมนอยกวา(\d+)วน", normalized
    )
    if not m:
        return None
    return {"requirement": "warranty_days", "value_days": int(m.group(1)), "confidence": "high"}


_SINGLE_EXTRACTORS = (
    extract_registered_capital_minimum,
    extract_bid_validity_days,
    extract_performance_bond_pct,
    extract_liquidated_damages_rate,
    extract_warranty_days,
)


def extract_all(text: str) -> dict:
    """Returns every matched numeric requirement pattern. A pattern that doesn't match is simply
    absent from the result — callers must not infer "not required" from an absent match; it means
    "not found by this extractor," which still needs a human/LLM read of the source TOR (see
    references/tor-requirement-patterns.md's qualitative-pattern section).
    """
    findings = [result for fn in _SINGLE_EXTRACTORS if (result := fn(text)) is not None]
    findings.extend(extract_project_experience_thresholds(text))
    return {
        "extracted_requirements": findings,
        "extractor_version": "seed-v1-from-real-TOR-1121000906",
    }
