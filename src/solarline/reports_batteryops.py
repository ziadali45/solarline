"""
Battery operations book: Cycle counts, thermal checks, state-of-health tests and
augmentation keep storage capacity contracted and safe.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def batteryops_book(store: store.Store, as_of: str) -> Book:
    """Battery operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "battery_cycles_reviewed",
                "battery_cycle_record",
                "COALESCE(SUM(cycles), 0)",
                "state = 'reviewed'",
            ),
            ("thermal_checks_closed", "battery_thermal_check", "COUNT(*)", "state = 'closed'"),
            (
                "battery_capacity_kwh",
                "state_of_health_test",
                "COALESCE(SUM(capacity_kwh), 0)",
                "state = 'accepted'",
            ),
            (
                "augmentation_kwh",
                "battery_augmentation",
                "COALESCE(SUM(added_kwh), 0)",
                "state = 'approved'",
            ),
        ),
    )
