"""Module operations book: Soiling losses, hot-spot scans, connector checks and string
balancing keep module yield honest."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def panelops_book(store: store.Store, as_of: str) -> Book:
    """Module operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "soiling_measurements_closed soiling_measurement count closed",
        "hotspot_modules_scanned hotspot_scan sum:modules_scanned closed",
        "connectors_checked connector_inspection sum:checked closed",
        "string_tests_accepted string_balance_test count accepted",
    )
