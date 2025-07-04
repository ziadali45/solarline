"""
Energy trading book: Power sold is power settled: PPAs, imbalance, guarantees of origin
and capacity bids reconcile to the meter.
"""

from __future__ import annotations

from typing import Any

from solarline import store, validation

Book = dict[str, Any]


def trading_book(store: store.Store, as_of: str) -> Book:
    """Energy trading position as of the stated day."""
    day = validation.parse_date("as_of", as_of)
    ppa_annual_mwh = store.aggregate(
        "SELECT COALESCE(SUM(annual_mwh), 0) AS v FROM "
        "power_purchase_agreement WHERE state = 'active'"
    )
    imbalance_charge_cents = store.aggregate(
        "SELECT COALESCE(SUM(charge_cents), 0) AS v FROM imbalance_settlement "
        "WHERE state = 'settled'"
    )
    guarantee_mwh_issued = store.aggregate(
        "SELECT COALESCE(SUM(mwh), 0) AS v FROM guarantee_of_origin WHERE state = 'issued'"
    )
    capacity_bid_kw = store.aggregate(
        "SELECT COALESCE(SUM(bid_kw), 0) AS v FROM capacity_bid WHERE state "
        "IN ('submitted','accepted')"
    )
    return {
        "as_of": day,
        "ppa_annual_mwh": ppa_annual_mwh["v"] if ppa_annual_mwh["v"] is not None else None,
        "imbalance_charge_cents": imbalance_charge_cents["v"]
        if imbalance_charge_cents["v"] is not None
        else None,
        "guarantee_mwh_issued": guarantee_mwh_issued["v"]
        if guarantee_mwh_issued["v"] is not None
        else None,
        "capacity_bid_kw": capacity_bid_kw["v"] if capacity_bid_kw["v"] is not None else None,
    }
