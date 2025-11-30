"""
Safety operations book: Permit audits, lifting plans, confined-space entries and
incident actions keep high-risk work controlled.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def safetyops_book(store: store.Store, as_of: str) -> Book:
    """Safety operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "permits_audited",
                "permit_audit",
                "COALESCE(SUM(permits_checked), 0)",
                "state = 'closed'",
            ),
            ("lifting_plans_approved", "lifting_plan", "COUNT(*)", "state = 'approved'"),
            ("confined_entries", "confined_space_entry", "COUNT(*)", "state = 'exited'"),
            ("incident_actions_verified", "incident_action", "COUNT(*)", "state = 'verified'"),
        ),
    )
