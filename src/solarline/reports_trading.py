"""
Energy trading book: Power sold is power settled: PPAs, imbalance, guarantees of origin
and capacity bids reconcile to the meter.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, aggregate_book


def trading_book(store: store.Store, as_of: str) -> Book:
    """Energy trading position as of the stated day."""
    return aggregate_book(
        store,
        as_of,
        (
            (
                "ppa_annual_mwh",
                "power_purchase_agreement",
                "COALESCE(SUM(annual_mwh), 0)",
                "state = 'active'",
            ),
            (
                "imbalance_charge_cents",
                "imbalance_settlement",
                "COALESCE(SUM(charge_cents), 0)",
                "state = 'settled'",
            ),
            (
                "guarantee_mwh_issued",
                "guarantee_of_origin",
                "COALESCE(SUM(mwh), 0)",
                "state = 'issued'",
            ),
            (
                "capacity_bid_kw",
                "capacity_bid",
                "COALESCE(SUM(bid_kw), 0)",
                "state IN ('submitted','accepted')",
            ),
        ),
    )
