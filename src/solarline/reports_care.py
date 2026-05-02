"""Customer care book: Complaints, satisfaction, escalations and service credits are
tracked to closure, not inbox memory."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def care_book(store: store.Store, as_of: str) -> Book:
    """Customer care position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "complaints_open complaint_case count open,investigating",
        "satisfaction_score_total satisfaction_survey sum:score reported",
        "escalations_open escalation_record count open,in_progress",
        "service_credit_cents service_credit_note sum:amount_cents issued,applied",
    )
