"""
Energy trading: Power sold is power settled: PPAs, imbalance, guarantees of origin and
capacity bids reconcile to the meter.
"""

from __future__ import annotations

from solarline import declarations

POWER_PURCHASE_AGREEMENT = declarations.chain(
    "commercial",
    name="power_purchase_agreement",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("offtaker"),
        declarations.integer("price_cents_per_mwh", minimum=0),
        declarations.integer("annual_mwh", minimum=0),
        declarations.day("starts_on"),
        declarations.day("ends_on"),
    ),
    states=("negotiating", "signed", "active", "expired"),
    readonly_fields=("site_id", "offtaker"),
    summary_fields=("site_id", "offtaker", "price_cents_per_mwh", "annual_mwh"),
    unique_fields=("site_id", "offtaker"),
)

IMBALANCE_SETTLEMENT = declarations.chain(
    "finance",
    name="imbalance_settlement",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("period_start"),
        declarations.integer("contracted_mwh", minimum=0),
        declarations.integer("delivered_mwh", minimum=0),
        declarations.cents("charge_cents", minimum=0),
    ),
    states=("open", "calculated", "settled", "disputed"),
    readonly_fields=("site_id", "period_start"),
    summary_fields=("site_id", "period_start", "contracted_mwh", "delivered_mwh"),
    unique_fields=("site_id", "period_start"),
)

GUARANTEE_OF_ORIGIN = declarations.chain(
    "commercial",
    name="guarantee_of_origin",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("registry_ref"),
        declarations.integer("mwh", minimum=0),
        declarations.day("issued_on"),
        declarations.day("expires_on"),
    ),
    states=("applied", "issued", "cancelled", "expired"),
    readonly_fields=("site_id", "registry_ref"),
    summary_fields=("site_id", "registry_ref", "mwh", "issued_on"),
    unique_fields=("registry_ref",),
)

CAPACITY_BID = declarations.chain(
    "commercial",
    name="capacity_bid",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("auction_ref"),
        declarations.integer("bid_kw", minimum=0),
        declarations.integer("available_kw", minimum=0),
        declarations.integer("price_cents_per_kw", minimum=0),
    ),
    states=("draft", "submitted", "accepted", "rejected"),
    readonly_fields=("site_id", "auction_ref"),
    summary_fields=("site_id", "auction_ref", "bid_kw", "available_kw"),
    unique_fields=("site_id", "auction_ref"),
)

ENTITIES = (POWER_PURCHASE_AGREEMENT, IMBALANCE_SETTLEMENT, GUARANTEE_OF_ORIGIN, CAPACITY_BID)
