"""
Fleet operations book: Vans carry crews and kit: inspections, fuel, licences and
servicing stay road-legal and costed.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def fleetops_book(store: store.Store, as_of: str) -> Book:
    """Fleet operations position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            ("vehicles_passed", "vehicle_inspection", "COUNT(*)", "state = 'passed'"),
            ("fuel_cost_cents", "fuel_log", "COALESCE(SUM(cost_cents), 0)", "state = 'posted'"),
            ("licences_checked", "driver_licence_check", "COUNT(*)", "state = 'checked'"),
            (
                "vehicle_service_cost_cents",
                "vehicle_service_record",
                "COALESCE(SUM(cost_cents), 0)",
                "state = 'closed'",
            ),
        ),
    )
