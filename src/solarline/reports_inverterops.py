"""
Inverter operations book: Derating, fans, capacitor banks and firmware configuration
keep inverters converting at rating.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def inverterops_book(store: store.Store, as_of: str) -> Book:
    """Inverter operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "derating_lost_kwh",
                "derating_event",
                "COALESCE(SUM(lost_kwh), 0)",
                "state = 'closed'",
            ),
            ("fans_replaced", "fan_replacement", "COUNT(*)", "state = 'verified'"),
            ("capacitor_banks_accepted", "capacitor_bank", "COUNT(*)", "state = 'accepted'"),
            ("firmware_configs_verified", "firmware_config", "COUNT(*)", "state = 'verified'"),
        ),
    )
