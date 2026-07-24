"""
Privacy operations book: Data subject requests, retention reviews and access audits keep
personal data governed.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def privacyops_book(store: store.Store, as_of: str) -> Book:
    """Privacy operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "subject_requests_done data_subject_request sum:requests_done completed",
        "retention_records_reviewed retention_review_record sum:records_reviewed accepted",
        "accounts_checked access_audit_record sum:accounts_checked reviewed",
        "consents_checked consent_record_audit sum:consents_checked reviewed",
        "breach_drill_cost_cents breach_drill_record sum:cost_cents completed",
    )
