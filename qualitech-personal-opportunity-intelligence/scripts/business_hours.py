"""Capability 11: Deadline & Effective Business-Hours Calculator.

All calculations run in Asia/Bangkok on the configured business calendar. Every result preserves
the raw deadline, timezone, and calculation inputs so the number is always traceable back to its
formula (see agent-skills-style input->formula->result->source discipline from the LeftClick
build; the same discipline applies here even though this is a different business).
"""
from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TIMEZONE = "Asia/Bangkok"
BUSINESS_START_HOUR = 9
BUSINESS_END_HOUR = 17
WORKDAYS = frozenset({0, 1, 2, 3, 4})  # Monday=0 .. Friday=4
# Placeholder — populate with Qualitech's actual observed public-holiday calendar (date objects)
# before this figure is used for a real go/no-go deadline decision.
HOLIDAYS: frozenset = frozenset()


def effective_business_hours(
    now: datetime,
    deadline: datetime,
    business_start: int = BUSINESS_START_HOUR,
    business_end: int = BUSINESS_END_HOUR,
    workdays: frozenset = WORKDAYS,
    holidays: frozenset = HOLIDAYS,
) -> float:
    """Business hours remaining between `now` and `deadline`, both timezone-aware and comparable."""
    if deadline <= now:
        return 0.0

    total_seconds = 0.0
    cursor = now
    while cursor.date() <= deadline.date():
        if cursor.weekday() in workdays and cursor.date() not in holidays:
            day_start = cursor.replace(hour=business_start, minute=0, second=0, microsecond=0)
            day_end = cursor.replace(hour=business_end, minute=0, second=0, microsecond=0)
            window_start = max(cursor, day_start)
            window_end = min(deadline, day_end)
            if window_end > window_start:
                total_seconds += (window_end - window_start).total_seconds()
        cursor = (cursor + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

    return round(total_seconds / 3600, 2)


def calculate(now: datetime, deadline_raw: datetime, deadline_timezone: str = TIMEZONE) -> dict:
    """Full traceable calculation: input -> formula inputs -> result -> source."""
    tz = ZoneInfo(deadline_timezone)
    if now.tzinfo is None:
        now = now.replace(tzinfo=tz)
    if deadline_raw.tzinfo is None:
        deadline_raw = deadline_raw.replace(tzinfo=tz)

    now_local = now.astimezone(tz)
    deadline_local = deadline_raw.astimezone(tz)
    hours = effective_business_hours(now_local, deadline_local)

    return {
        "raw_deadline": deadline_raw.isoformat(),
        "timezone": deadline_timezone,
        "calculation_inputs": {
            "now": now_local.isoformat(),
            "business_start_hour": BUSINESS_START_HOUR,
            "business_end_hour": BUSINESS_END_HOUR,
            "workdays": sorted(WORKDAYS),
            "holidays_count": len(HOLIDAYS),
        },
        "effective_hours": hours,
    }
