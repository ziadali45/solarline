"""Community engagement book: Consultation, benefit funds, objections and neighbour notice
keep planning consent durable."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def engagement_book(store: store.Store, as_of: str) -> Book:
    """Community engagement position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "consultation_responses stakeholder_consultation sum:responses closed,reported",
        "benefit_disbursed_cents community_benefit_fund sum:disbursed_cents disbursing",
        "objections_open planning_objection count received",
        "households_notified neighbour_notification sum:households sent,acknowledged",
    )
