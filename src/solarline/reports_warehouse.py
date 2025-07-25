"""
Warehouse and stores book: Pallets, locations and cycle counts keep spares findable when
a site is down.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def warehouse_book(store: store.Store, as_of: str) -> Book:
    """Warehouse and stores position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    warehouse_pallets_used = store.aggregate(
        "SELECT COALESCE(SUM(used_pallets), 0) AS v FROM warehouse_location "
        "WHERE state IN ('active','full')"
    )
    cycle_counts_reconciled = store.aggregate(
        "SELECT COUNT(*) AS v FROM cycle_count WHERE state = 'reconciled'"
    )
    pallets_stored = store.aggregate(
        "SELECT COUNT(*) AS v FROM pallet_record WHERE state = 'stored'"
    )
    goods_issued_units = store.aggregate(
        "SELECT COALESCE(SUM(quantity), 0) AS v FROM goods_issue WHERE state = 'issued'"
    )
    return {
        "as_of": day,
        "warehouse_pallets_used": warehouse_pallets_used["v"]
        if warehouse_pallets_used["v"] is not None
        else None,
        "cycle_counts_reconciled": cycle_counts_reconciled["v"]
        if cycle_counts_reconciled["v"] is not None
        else None,
        "pallets_stored": pallets_stored["v"] if pallets_stored["v"] is not None else None,
        "goods_issued_units": goods_issued_units["v"]
        if goods_issued_units["v"] is not None
        else None,
    }
