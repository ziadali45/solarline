"""
Electrical design review book: Designs are checked before they are built: reviews, cable
schedules, protection coordination and earthing.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def design_book(store: store.Store, as_of: str) -> Book:
    """Electrical design review position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("designs_approved", "electrical_design_review", "COUNT(*)", "state = 'approved'"),
            ("cable_schedules_issued", "cable_schedule", "COUNT(*)", "state = 'issued'"),
            (
                "coordination_studies_issued",
                "protection_coordination_study",
                "COUNT(*)",
                "state = 'issued'",
            ),
            (
                "earthing_designs_approved",
                "earthing_design",
                "COUNT(*)",
                "state IN ('approved','built')",
            ),
        ),
    )
