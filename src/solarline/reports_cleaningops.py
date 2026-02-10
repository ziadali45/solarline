"""
Cleaning operations book: Wash cycles, water use and soiling recovery keep cleaning
worth its cost.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def cleaningops_book(store: store.Store, as_of: str) -> Book:
    """Cleaning operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "rows_washed wash_cycle sum:rows_washed completed",
        "recovery_bp soiling_recovery_check sum:recovery_bp verified",
        "water_litres cleaning_water_account sum:litres_used accepted",
        "robot_service_cost_cents robot_cleaner_service sum:cost_cents completed",
        "cleaning_value_cents cleaning_contract_review sum:value_cents accepted",
    )
