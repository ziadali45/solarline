"""
Customer care book: Complaints, satisfaction, escalations and service credits are
tracked to closure, not inbox memory.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def care_book(store: store.Store, as_of: str) -> Book:
    """Customer care position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("complaints_open", "complaint_case", "COUNT(*)", "state IN ('open','investigating')"),
            (
                "satisfaction_score_total",
                "satisfaction_survey",
                "COALESCE(SUM(score), 0)",
                "state = 'reported'",
            ),
            (
                "escalations_open",
                "escalation_record",
                "COUNT(*)",
                "state IN ('open','in_progress')",
            ),
            (
                "service_credit_cents",
                "service_credit_note",
                "COALESCE(SUM(amount_cents), 0)",
                "state IN ('issued','applied')",
            ),
        ),
    )
