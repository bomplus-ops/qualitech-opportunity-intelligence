"""Capability 8 (Opportunity Normalizer) + Capability 9 (Qualitech Taxonomy Matcher).

Produces the canonical opportunity record and classifies taxonomy fit using the seed rules in
references/service-taxonomy.md and the governed ambiguity precedent in references/decision-contract.md.

Also holds the governed vocabulary constants shared across every other script in this package —
see references/decision-contract.md, which this module must stay byte-identical to in meaning.
"""
from __future__ import annotations

# --- Governed vocabulary (references/decision-contract.md) -----------------------------------
EVIDENCE_LABELS = {"CONFIRMED", "TBC", "ASSUMPTION", "PROXY"}
GATE_STATUSES = {"PASS", "HOLD", "BLOCKED"}
SCORE_TIERS = {"HOT_PURSUE", "REVIEW", "WATCH", "ARCHIVE"}
EFFECTIVE_RECOMMENDATIONS = SCORE_TIERS | {"HOLD", "BLOCKED"}
A1_ACTIONS = {"A1_PREPARED", "AVAILABLE_ON_REQUEST", "NONE"}
BID_DECISIONS = {None, "GO", "CONDITIONAL_GO", "NO_GO"}
COVERAGE_STATES = {"FULL", "PARTIAL"}

REQUIRED_FIELDS = ["client", "title", "scope_text"]

# --- Taxonomy fit (seed rules — references/service-taxonomy.md is the governed source) --------
FFS_MARKERS = (
    "fitness-for-service",
    "fitness for service",
    "remaining life certification",
    "remaining-life certification",
    "ffs acceptance",
)
# Confirmed capability gap under the current baseline (references/decision-contract.md's
# canonical ambiguity precedent).
CAPABILITY_GAP_METHOD_MARKERS = (
    "satellite deformation",
    "gnss deformation",
    "geodetic platform deformation",
    "insar deformation",
)
AMBIGUOUS_METHOD_MARKERS = ("deformation survey",)


def classify_taxonomy(scope_text: str) -> dict:
    """Returns a taxonomy_status plus the evidence label backing that status.

    taxonomy_status values: OUT_OF_TAXONOMY, BLOCKED_CAPABILITY_GAP, AMBIGUOUS_METHOD_PENDING,
    PENDING_CLASSIFICATION, IN_TAXONOMY.

    IN_TAXONOMY is never returned here today: the seed taxonomy in service-taxonomy.md is not yet
    governed, so a genuine in-taxonomy match can only be asserted once real Qualitech definitions
    replace the seed content. Callers that need an IN_TAXONOMY opportunity for testing gate/score
    logic in isolation pass that status directly rather than relying on this classifier.
    """
    text = (scope_text or "").lower()

    if any(marker in text for marker in FFS_MARKERS):
        return {
            "taxonomy_status": "OUT_OF_TAXONOMY",
            "reason": "Scope requests Fitness-for-Service (FFS) work, which is not an approved "
                      "Qualitech capability in this system.",
            "evidence_label": "CONFIRMED",
        }

    if any(marker in text for marker in CAPABILITY_GAP_METHOD_MARKERS):
        return {
            "taxonomy_status": "BLOCKED_CAPABILITY_GAP",
            "reason": "Explicit satellite/GNSS/geodetic platform-deformation monitoring method "
                      "is a confirmed capability gap under the current baseline.",
            "evidence_label": "CONFIRMED",
        }

    if any(marker in text for marker in AMBIGUOUS_METHOD_MARKERS):
        return {
            "taxonomy_status": "AMBIGUOUS_METHOD_PENDING",
            "reason": "Scope mentions a deformation survey with no work method specified. The "
                      "decisive factor is method, not the phrase alone — pending confirmation.",
            "evidence_label": "PROXY",
        }

    return {
        "taxonomy_status": "PENDING_CLASSIFICATION",
        "reason": "No governed taxonomy match available yet (service-taxonomy.md seed content "
                  "only) — requires classification against Qualitech's approved definitions.",
        "evidence_label": "PROXY",
    }


SUPPRESSION_MARKERS = (
    "office supplies",
    "stationery",
    "catering services",
    "recruitment agency",
    "software license renewal",
    "furniture procurement",
    "printer toner",
)


def is_low_value_noise(scope_text: str) -> bool:
    """Governed negative-rule suppression for unrelated goods/services notices (capability 17)."""
    text = (scope_text or "").lower()
    return any(marker in text for marker in SUPPRESSION_MARKERS)


def normalize(raw: dict) -> dict:
    """Capability 8: produce the canonical opportunity record from extracted raw fields."""
    missing = [f for f in REQUIRED_FIELDS if not raw.get(f)]

    record = {
        "client": raw.get("client"),
        "title": raw.get("title"),
        "reference": raw.get("reference"),
        "event_dates": raw.get("event_dates", {}),
        "deadline": raw.get("deadline"),
        "deadline_timezone": raw.get("deadline_timezone", "Asia/Bangkok"),
        "submission_method": raw.get("submission_method"),
        "geography": raw.get("geography"),
        "scope_text": raw.get("scope_text", ""),
        "requirements": raw.get("requirements", []),
        "contacts": raw.get("contacts", []),
        "source_documents": raw.get("source_documents", []),
        "lifecycle_status": raw.get("lifecycle_status", "NEW"),
        "governing_tor": raw.get("governing_tor"),  # {"status": "CURRENT"|"MISSING", "evidence_label": ...}
        "missing_required_fields": missing,
    }

    taxonomy = classify_taxonomy(record["scope_text"])
    record["taxonomy_status"] = taxonomy["taxonomy_status"]
    record["taxonomy_reason"] = taxonomy["reason"]
    record["taxonomy_evidence_label"] = taxonomy["evidence_label"]
    record["is_low_value_noise"] = is_low_value_noise(record["scope_text"])

    return record
