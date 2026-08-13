"""Capability 5: Deduplication & Change Detector.

Resolves duplicate notices/documents into one canonical opportunity per client+reference and
emits exactly one of the governed change events, or None when nothing material changed.
"""
from __future__ import annotations

CHANGE_EVENTS = {"NEW", "UPDATED", "DEADLINE_CHANGED", "CANCELLED", "AWARDED", "REOPENED"}
TERMINAL_STATUSES = {"CANCELLED", "AWARDED"}
TRACKED_FIELDS = ("title", "deadline", "scope_text", "submission_method", "geography", "lifecycle_status")


def canonical_key(record: dict) -> str:
    """Stable dedup key: prefer the tender reference; fall back to client+title."""
    ref = (record.get("reference") or "").strip().lower()
    if ref:
        return f"ref:{ref}"
    client = (record.get("client") or "").strip().lower()
    title = (record.get("title") or "").strip().lower()
    return f"ct:{client}|{title}"


def dedupe_and_diff(store: dict, incoming: dict) -> tuple[dict, str | None]:
    """Merge `incoming` into `store` (keyed by canonical_key), returning (canonical_record, event).

    `store` is mutated in place. `event` is one of CHANGE_EVENTS, or None if the incoming record
    is a duplicate with no material change (nothing should be emitted to the user in that case).
    """
    key = canonical_key(incoming)
    existing = store.get(key)

    if existing is None:
        store[key] = incoming
        return incoming, "NEW"

    incoming_status = (incoming.get("lifecycle_status") or "").upper()
    existing_status = (existing.get("lifecycle_status") or "").upper()
    merged = {**existing, **incoming}

    if incoming_status == "CANCELLED":
        store[key] = merged
        return merged, "CANCELLED"

    if incoming_status == "AWARDED":
        store[key] = merged
        return merged, "AWARDED"

    if existing_status in TERMINAL_STATUSES and incoming_status not in TERMINAL_STATUSES and incoming_status:
        store[key] = merged
        return merged, "REOPENED"

    if incoming.get("deadline") is not None and incoming.get("deadline") != existing.get("deadline"):
        store[key] = merged
        return merged, "DEADLINE_CHANGED"

    if any(incoming.get(f) is not None and incoming.get(f) != existing.get(f) for f in TRACKED_FIELDS):
        store[key] = merged
        return merged, "UPDATED"

    return existing, None
