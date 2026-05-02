"""
Seismic operations book: Anchorage checks, racking reviews and post-event inspections
keep arrays secured.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def seismicops_book(store: store.Store, as_of: str) -> Book:
    """Seismic operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "anchors_checked anchorage_check sum:anchors_checked verified",
        "seismic_reviews racking_seismic_review count accepted",
        "rows_inspected post_event_inspection sum:rows_inspected passed",
        "retorque_cost_cents anchor_retorque sum:cost_cents completed",
        "movement_surveys foundation_movement_survey count reviewed",
    )
