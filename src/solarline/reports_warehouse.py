"""
Warehouse and stores book: Pallets, locations and cycle counts keep spares findable when
a site is down.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def warehouse_book(store: store.Store, as_of: str) -> Book:
    """Warehouse and stores position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "warehouse_pallets_used",
                "warehouse_location",
                "COALESCE(SUM(used_pallets), 0)",
                "state IN ('active','full')",
            ),
            ("cycle_counts_reconciled", "cycle_count", "COUNT(*)", "state = 'reconciled'"),
            ("pallets_stored", "pallet_record", "COUNT(*)", "state = 'stored'"),
            ("goods_issued_units", "goods_issue", "COALESCE(SUM(quantity), 0)", "state = 'issued'"),
        ),
    )
