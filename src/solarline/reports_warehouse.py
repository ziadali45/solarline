"""Warehouse and stores book: Pallets, locations and cycle counts keep spares findable when
a site is down."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def warehouse_book(store: store.Store, as_of: str) -> Book:
    """Warehouse and stores position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "warehouse_pallets_used warehouse_location sum:used_pallets active,full",
        "cycle_counts_reconciled cycle_count count reconciled",
        "pallets_stored pallet_record count stored",
        "goods_issued_units goods_issue sum:quantity issued",
    )
