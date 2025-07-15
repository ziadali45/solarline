"""
Customer care book: Complaints, satisfaction, escalations and service credits are
tracked to closure, not inbox memory.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def care_book(store: store.Store, as_of: str) -> Book:
    """Customer care position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    complaints_open = store.aggregate(
        "SELECT COUNT(*) AS v FROM complaint_case WHERE state IN ('open','investigating')"
    )
    satisfaction_score_total = store.aggregate(
        "SELECT COALESCE(SUM(score), 0) AS v FROM satisfaction_survey WHERE state = 'reported'"
    )
    escalations_open = store.aggregate(
        "SELECT COUNT(*) AS v FROM escalation_record WHERE state IN ('open','in_progress')"
    )
    service_credit_cents = store.aggregate(
        "SELECT COALESCE(SUM(amount_cents), 0) AS v FROM service_credit_note "
        "WHERE state IN ('issued','applied')"
    )
    return {
        "as_of": day,
        "complaints_open": complaints_open["v"] if complaints_open["v"] is not None else None,
        "satisfaction_score_total": satisfaction_score_total["v"]
        if satisfaction_score_total["v"] is not None
        else None,
        "escalations_open": escalations_open["v"] if escalations_open["v"] is not None else None,
        "service_credit_cents": service_credit_cents["v"]
        if service_credit_cents["v"] is not None
        else None,
    }
