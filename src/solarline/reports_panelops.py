"""
Module operations book: Soiling losses, hot-spot scans, connector checks and string
balancing keep module yield honest.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def panelops_book(store: store.Store, as_of: str) -> Book:
    """Module operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("soiling_measurements_closed", "soiling_measurement", "COUNT(*)", "state = 'closed'"),
            (
                "hotspot_modules_scanned",
                "hotspot_scan",
                "COALESCE(SUM(modules_scanned), 0)",
                "state = 'closed'",
            ),
            (
                "connectors_checked",
                "connector_inspection",
                "COALESCE(SUM(checked), 0)",
                "state = 'closed'",
            ),
            ("string_tests_accepted", "string_balance_test", "COUNT(*)", "state = 'accepted'"),
        ),
    )
