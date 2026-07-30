"""
Stocktake operations book: Cycle counts, variance reviews and obsolescence checks keep
stock truthful.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def stocktakeops_book(store: store.Store, as_of: str) -> Book:
    """Stocktake operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "cycle_lines_counted cycle_count_record sum:lines_counted completed",
        "variance_units variance_review_record sum:variance_units accepted",
        "stock_lines_checked obsolescence_check_record sum:lines_checked verified",
        "bins_checked bin_location_audit sum:bins_checked reviewed",
        "adjustment_value_cents stock_adjustment_record sum:value_cents completed",
    )
