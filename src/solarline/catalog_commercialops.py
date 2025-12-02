"""
Commercial operations: Tender bids, framework agreements, rebate claims and price
reviews keep the commercial book disciplined.
"""

from __future__ import annotations

from solarline import declarations

TENDER_BID = declarations.chain(
    "commercial",
    name="tender_bid",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "text:tender_ref",
        "cents:bid_cents",
        "cents:floor_cents",
        "day:submitted_on",
    ),
    states=("draft", "submitted", "decided"),
    readonly_fields=("customer_id", "tender_ref"),
    summary_fields=("customer_id", "tender_ref", "bid_cents", "floor_cents"),
    unique_fields=("tender_ref",),
)

FRAMEWORK_AGREEMENT = declarations.chain(
    "commercial",
    name="framework_agreement",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "text:framework_ref",
        "cents:ceiling_cents",
        "cents:committed_cents",
        "day:expires_on",
    ),
    states=("draft", "active", "expired"),
    readonly_fields=("customer_id", "framework_ref"),
    summary_fields=("customer_id", "framework_ref", "ceiling_cents", "committed_cents"),
    unique_fields=("framework_ref",),
)

REBATE_CLAIM = declarations.chain(
    "finance",
    name="rebate_claim",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "cents:claimed_cents",
        "cents:eligible_cents",
        "day:claimed_on",
        "text:scheme",
    ),
    states=("draft", "submitted", "paid"),
    readonly_fields=("customer_id", "claimed_cents"),
    summary_fields=("customer_id", "claimed_cents", "eligible_cents", "claimed_on"),
    unique_fields=("customer_id", "scheme", "claimed_on"),
)

PRICE_REVIEW = declarations.chain(
    "commercial",
    name="price_review",
    fields=declarations.field_spec(
        "ref:customer_id:customer", "bp:increase_bp", "bp:cap_bp", "day:effective_on", "text:basis"
    ),
    states=("proposed", "agreed", "applied"),
    readonly_fields=("customer_id", "increase_bp"),
    summary_fields=("customer_id", "increase_bp", "cap_bp", "effective_on"),
    unique_fields=("customer_id", "effective_on"),
)

ENTITIES = (TENDER_BID, FRAMEWORK_AGREEMENT, REBATE_CLAIM, PRICE_REVIEW)
