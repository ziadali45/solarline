"""Battery operations book: Cycle counts, thermal checks, state-of-health tests and
augmentation keep storage capacity contracted and safe."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def batteryops_book(store: store.Store, as_of: str) -> Book:
    """Battery operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "battery_cycles_reviewed battery_cycle_record sum:cycles reviewed",
        "thermal_checks_closed battery_thermal_check count closed",
        "battery_capacity_kwh state_of_health_test sum:capacity_kwh accepted",
        "augmentation_kwh battery_augmentation sum:added_kwh approved",
    )
