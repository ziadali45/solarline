"""Logistics and freight book: Shipments, customs, freight invoices and route surveys get
modules to site without surprises."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def logistics_book(store: store.Store, as_of: str) -> Book:
    """Logistics and freight position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "pallets_planned shipment_plan sum:pallet_count planned,booked",
        "customs_duty_cents customs_entry sum:duty_cents cleared",
        "freight_approved_cents freight_invoice sum:amount_cents approved",
        "routes_approved route_survey count approved",
    )
