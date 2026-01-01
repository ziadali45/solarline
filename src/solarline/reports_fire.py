"""
Fire safety book: DC arcs and hot batteries are the fire load: assessments, isolators,
runaway plans and fire breaks stay current.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def fire_book(store: store.Store, as_of: str) -> Book:
    """Fire safety position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("fire_assessments_issued", "fire_risk_assessment", "COUNT(*)", "state = 'issued'"),
            (
                "isolators_inspected",
                "dc_isolator_inspection",
                "COUNT(*)",
                "state IN ('inspected','passed')",
            ),
            ("runaway_plans_approved", "thermal_runaway_plan", "COUNT(*)", "state = 'approved'"),
            ("fire_breaks_closed", "fire_break_inspection", "COUNT(*)", "state = 'closed'"),
        ),
    )
