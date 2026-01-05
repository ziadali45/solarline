"""Energy trading book: Power sold is power settled: PPAs, imbalance, guarantees of origin
and capacity bids reconcile to the meter."""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def trading_book(store: store.Store, as_of: str) -> Book:
    """Energy trading position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "ppa_annual_mwh power_purchase_agreement sum:annual_mwh active",
        "imbalance_charge_cents imbalance_settlement sum:charge_cents settled",
        "guarantee_mwh_issued guarantee_of_origin sum:mwh issued",
        "capacity_bid_kw capacity_bid sum:bid_kw submitted,accepted",
    )
