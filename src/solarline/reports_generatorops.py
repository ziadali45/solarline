"""
Generator operations book: Backup generator tests, fuel checks and load bank runs keep
standby ready.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def generatorops_book(store: store.Store, as_of: str) -> Book:
    """Generator operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "generator_starts_passed generator_start_test sum:starts_passed passed",
        "fuel_water_ppm fuel_quality_check sum:water_ppm verified",
        "load_bank_cost_cents load_bank_run_record sum:cost_cents completed",
        "fuel_litres_stored fuel_tank_inspection sum:litres_stored passed",
        "generator_cost_cents generator_service_visit sum:cost_cents completed",
    )
