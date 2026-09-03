"""
Drainage operations book: Drainage inspections, abstraction metering and flood checks
keep water managed.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def drainageops_book(store: store.Store, as_of: str) -> Book:
    """Drainage operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "drains_checked drainage_inspection_record sum:drains_checked verified",
        "kilolitres_used abstraction_meter_reading sum:kilolitres_used reviewed",
        "flood_defences_checked flood_defence_check sum:defences_checked passed",
        "silt_traps_serviced silt_trap_service sum:traps_serviced completed",
        "water_samples_taken water_sampling_round sum:samples_taken completed",
    )
