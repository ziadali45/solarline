"""
Grid operations book: Outage notices, switching orders, protection settings and metering
points keep the network operator relationship exact.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def gridops_book(store: store.Store, as_of: str) -> Book:
    """Grid operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("outages_acknowledged", "outage_notice", "COUNT(*)", "state = 'acknowledged'"),
            ("switching_orders_approved", "switching_order", "COUNT(*)", "state = 'approved'"),
            ("protection_settings_applied", "protection_setting", "COUNT(*)", "state = 'applied'"),
            (
                "metering_capacity_kw",
                "metering_point",
                "COALESCE(SUM(capacity_kw), 0)",
                "state = 'registered'",
            ),
        ),
    )
