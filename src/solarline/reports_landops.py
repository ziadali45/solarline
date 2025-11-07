"""
Land operations book: Access tracks, drainage ditches, fencing and grazing keep the
leased land workable and the landlord relationship intact.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def landops_book(store: store.Store, as_of: str) -> Book:
    """Land operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("track_inspections_closed", "access_track_inspection", "COUNT(*)", "state = 'closed'"),
            (
                "ditch_metres_verified",
                "drainage_ditch_clearance",
                "COALESCE(SUM(length_m), 0)",
                "state = 'verified'",
            ),
            ("fence_inspections_closed", "fence_inspection", "COUNT(*)", "state = 'closed'"),
            (
                "sheep_grazing",
                "grazing_agreement",
                "COALESCE(SUM(sheep_count), 0)",
                "state = 'active'",
            ),
        ),
    )
