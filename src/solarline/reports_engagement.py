"""
Community engagement book: Consultation, benefit funds, objections and neighbour notice
keep planning consent durable.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def engagement_book(store: store.Store, as_of: str) -> Book:
    """Community engagement position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "consultation_responses",
                "stakeholder_consultation",
                "COALESCE(SUM(responses), 0)",
                "state IN ('closed','reported')",
            ),
            (
                "benefit_disbursed_cents",
                "community_benefit_fund",
                "COALESCE(SUM(disbursed_cents), 0)",
                "state = 'disbursing'",
            ),
            ("objections_open", "planning_objection", "COUNT(*)", "state = 'received'"),
            (
                "households_notified",
                "neighbour_notification",
                "COALESCE(SUM(households), 0)",
                "state IN ('sent','acknowledged')",
            ),
        ),
    )
