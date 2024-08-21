"""Reliability and ageing arithmetic for O&M reporting."""

from __future__ import annotations

from datetime import date

from solarline import validation
from solarline.errors import InputError


def availability_bp(uptime_hours: int, period_hours: int) -> int:
    validation.require_non_negative("uptime_hours", uptime_hours)
    validation.require_positive("period_hours", period_hours)
    if uptime_hours > period_hours:
        raise InputError("bad_value", "uptime cannot exceed the period")
    return uptime_hours * 10000 // period_hours


def mtbf_hours(operating_hours: int, failures: int) -> int | None:
    """Mean time between failures; None when nothing has failed."""
    validation.require_non_negative("operating_hours", operating_hours)
    validation.require_non_negative("failures", failures)
    if failures == 0:
        return None
    return operating_hours // failures


def age_days(on: str, as_of: str) -> int:
    """Whole days from a stored date to the as-of date, may be negative."""
    return (validation.stored_date(as_of) - validation.stored_date(on)).days


def ageing_bucket(days: int) -> str:
    if days < 0:
        return "not_due"
    if days <= 30:
        return "0_30"
    if days <= 60:
        return "31_60"
    if days <= 90:
        return "61_90"
    return "over_90"


def sla_met_bp(resolved_within_sla: int, resolved_total: int) -> int | None:
    validation.require_non_negative("resolved_within_sla", resolved_within_sla)
    validation.require_non_negative("resolved_total", resolved_total)
    if resolved_total == 0:
        return None
    if resolved_within_sla > resolved_total:
        raise InputError("bad_value", "within-SLA cannot exceed resolved total")
    return resolved_within_sla * 10000 // resolved_total


def next_due_date(last_done: str, interval_days: int) -> str:
    validation.require_positive("interval_days", interval_days)
    return date.fromordinal(
        validation.stored_date(last_done).toordinal() + interval_days
    ).isoformat()


def warranty_days_remaining(expires_on: str, as_of: str) -> int:
    return (validation.stored_date(expires_on) - validation.stored_date(as_of)).days
