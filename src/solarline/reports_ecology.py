"""Ecology enhancements book: Hedgerows, ponds, bat boxes and wildflower strips deliver the
biodiversity the consent promised."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def ecology_book(store: store.Store, as_of: str) -> Book:
    """Ecology enhancements position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "hedgerow_length_m hedgerow_planting sum:length_m established",
        "pond_area_m2 pond_creation sum:area_m2 filled,monitored",
        "bat_boxes_installed bat_box count installed,inspected,occupied",
        "wildflower_area_m2 wildflower_strip sum:area_m2 flowering",
    )
