"""
Energy trading: Power sold is power settled: PPAs, imbalance, guarantees of origin and
capacity bids reconcile to the meter.
"""

from __future__ import annotations

from solarline import declarations

POWER_PURCHASE_AGREEMENT = declarations.chain(
    "commercial",
    name="power_purchase_agreement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:offtaker",
        "int:price_cents_per_mwh",
        "int:annual_mwh",
        "day:starts_on",
        "day:ends_on",
    ),
    states=("negotiating", "signed", "active", "expired"),
    readonly_fields=("site_id", "offtaker"),
    summary_fields=("site_id", "offtaker", "price_cents_per_mwh", "annual_mwh"),
    unique_fields=("site_id", "offtaker"),
)

IMBALANCE_SETTLEMENT = declarations.chain(
    "finance",
    name="imbalance_settlement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:period_start",
        "int:contracted_mwh",
        "int:delivered_mwh",
        "cents:charge_cents",
    ),
    states=("open", "calculated", "settled", "disputed"),
    readonly_fields=("site_id", "period_start"),
    summary_fields=("site_id", "period_start", "contracted_mwh", "delivered_mwh"),
    unique_fields=("site_id", "period_start"),
)

GUARANTEE_OF_ORIGIN = declarations.chain(
    "commercial",
    name="guarantee_of_origin",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:registry_ref", "int:mwh", "day:issued_on", "day:expires_on"
    ),
    states=("applied", "issued", "cancelled", "expired"),
    readonly_fields=("site_id", "registry_ref"),
    summary_fields=("site_id", "registry_ref", "mwh", "issued_on"),
    unique_fields=("registry_ref",),
)

CAPACITY_BID = declarations.chain(
    "commercial",
    name="capacity_bid",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:auction_ref",
        "int:bid_kw",
        "int:available_kw",
        "int:price_cents_per_kw",
    ),
    states=("draft", "submitted", "accepted", "rejected"),
    readonly_fields=("site_id", "auction_ref"),
    summary_fields=("site_id", "auction_ref", "bid_kw", "available_kw"),
    unique_fields=("site_id", "auction_ref"),
)

ENTITIES = (POWER_PURCHASE_AGREEMENT, IMBALANCE_SETTLEMENT, GUARANTEE_OF_ORIGIN, CAPACITY_BID)
