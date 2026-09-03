"""
Relay operations book: Protection relay tests, setting audits and event reviews keep
tripping correct.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def relayops_book(store: store.Store, as_of: str) -> Book:
    """Relay operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "relay_elements_tested relay_injection_test sum:elements_tested passed",
        "settings_checked setting_audit_record sum:settings_checked reviewed",
        "events_reviewed event_record_review sum:events_reviewed accepted",
        "trip_voltage_mv battery_trip_test sum:voltage_mv passed",
        "relay_update_cost_cents relay_firmware_update sum:cost_cents completed",
    )
