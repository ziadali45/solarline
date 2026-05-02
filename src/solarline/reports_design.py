"""Electrical design review book: Designs are checked before they are built: reviews, cable
schedules, protection coordination and earthing."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def design_book(store: store.Store, as_of: str) -> Book:
    """Electrical design review position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "designs_approved electrical_design_review count approved",
        "cable_schedules_issued cable_schedule count issued",
        "coordination_studies_issued protection_coordination_study count issued",
        "earthing_designs_approved earthing_design count approved,built",
    )
