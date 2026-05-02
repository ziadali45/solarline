"""Land operations book: Access tracks, drainage ditches, fencing and grazing keep the
leased land workable and the landlord relationship intact."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def landops_book(store: store.Store, as_of: str) -> Book:
    """Land operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "track_inspections_closed access_track_inspection count closed",
        "ditch_metres_verified drainage_ditch_clearance sum:length_m verified",
        "fence_inspections_closed fence_inspection count closed",
        "sheep_grazing grazing_agreement sum:sheep_count active",
    )
