"""
Mounting hardware book: Rails, clamps, ballast and tracker drives hold modules at design
tilt through design wind.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def mounting_book(store: store.Store, as_of: str) -> Book:
    """Mounting hardware position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("rails_inspected", "mounting_rail", "COUNT(*)", "state = 'inspected'"),
            (
                "clamps_verified",
                "clamp_record",
                "COALESCE(SUM(clamp_count), 0)",
                "state = 'verified'",
            ),
            (
                "ballast_blocks_accepted",
                "ballast_block",
                "COALESCE(SUM(block_count), 0)",
                "state = 'accepted'",
            ),
            ("tracker_drives_active", "tracker_drive", "COUNT(*)", "state = 'active'"),
        ),
    )
