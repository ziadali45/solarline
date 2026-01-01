"""
Ecology enhancements book: Hedgerows, ponds, bat boxes and wildflower strips deliver the
biodiversity the consent promised.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def ecology_book(store: store.Store, as_of: str) -> Book:
    """Ecology enhancements position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "hedgerow_length_m",
                "hedgerow_planting",
                "COALESCE(SUM(length_m), 0)",
                "state = 'established'",
            ),
            (
                "pond_area_m2",
                "pond_creation",
                "COALESCE(SUM(area_m2), 0)",
                "state IN ('filled','monitored')",
            ),
            (
                "bat_boxes_installed",
                "bat_box",
                "COUNT(*)",
                "state IN ('installed','inspected','occupied')",
            ),
            (
                "wildflower_area_m2",
                "wildflower_strip",
                "COALESCE(SUM(area_m2), 0)",
                "state = 'flowering'",
            ),
        ),
    )
