"""
Fleet operations book: Vans carry crews and kit: inspections, fuel, licences and
servicing stay road-legal and costed.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def fleetops_book(store: store.Store, as_of: str) -> Book:
    """Fleet operations position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    vehicles_passed = store.aggregate(
        "SELECT COUNT(*) AS v FROM vehicle_inspection WHERE state = 'passed'"
    )
    fuel_cost_cents = store.aggregate(
        "SELECT COALESCE(SUM(cost_cents), 0) AS v FROM fuel_log WHERE state = 'posted'"
    )
    licences_checked = store.aggregate(
        "SELECT COUNT(*) AS v FROM driver_licence_check WHERE state = 'checked'"
    )
    vehicle_service_cost_cents = store.aggregate(
        "SELECT COALESCE(SUM(cost_cents), 0) AS v FROM vehicle_service_record "
        "WHERE state = 'closed'"
    )
    return {
        "as_of": day,
        "vehicles_passed": vehicles_passed["v"] if vehicles_passed["v"] is not None else None,
        "fuel_cost_cents": fuel_cost_cents["v"] if fuel_cost_cents["v"] is not None else None,
        "licences_checked": licences_checked["v"] if licences_checked["v"] is not None else None,
        "vehicle_service_cost_cents": vehicle_service_cost_cents["v"]
        if vehicle_service_cost_cents["v"] is not None
        else None,
    }
