"""Fleet operations book: Vans carry crews and kit: inspections, fuel, licences and
servicing stay road-legal and costed."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def fleetops_book(store: store.Store, as_of: str) -> Book:
    """Fleet operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "vehicles_passed vehicle_inspection count passed",
        "fuel_cost_cents fuel_log sum:cost_cents posted",
        "licences_checked driver_licence_check count checked",
        "vehicle_service_cost_cents vehicle_service_record sum:cost_cents closed",
    )
