"""Weather resilience book: Snow, wind and hail loads are assessed against the mounting,
and storm damage is inspected before re-energising."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def storm_book(store: store.Store, as_of: str) -> Book:
    """Weather resilience position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "snow_assessments_issued snow_load_assessment count issued",
        "wind_tests_passed wind_uplift_test count passed",
        "hail_records_verified hail_resistance_record count verified",
        "storm_inspections_cleared storm_damage_inspection count cleared",
    )
