"""Mounting hardware book: Rails, clamps, ballast and tracker drives hold modules at design
tilt through design wind."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def mounting_book(store: store.Store, as_of: str) -> Book:
    """Mounting hardware position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "rails_inspected mounting_rail count inspected",
        "clamps_verified clamp_record sum:clamp_count verified",
        "ballast_blocks_accepted ballast_block sum:block_count accepted",
        "tracker_drives_active tracker_drive count active",
    )
