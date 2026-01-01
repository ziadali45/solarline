"""
Logistics and freight book: Shipments, customs, freight invoices and route surveys get
modules to site without surprises.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def logistics_book(store: store.Store, as_of: str) -> Book:
    """Logistics and freight position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "pallets_planned",
                "shipment_plan",
                "COALESCE(SUM(pallet_count), 0)",
                "state IN ('planned','booked')",
            ),
            (
                "customs_duty_cents",
                "customs_entry",
                "COALESCE(SUM(duty_cents), 0)",
                "state = 'cleared'",
            ),
            (
                "freight_approved_cents",
                "freight_invoice",
                "COALESCE(SUM(amount_cents), 0)",
                "state = 'approved'",
            ),
            ("routes_approved", "route_survey", "COUNT(*)", "state = 'approved'"),
        ),
    )
