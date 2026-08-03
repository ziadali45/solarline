"""
Capacity operations: Nameplate audits, export tests and capacity claims keep declared
megawatts honest.
"""

from __future__ import annotations

from solarline import declarations

NAMEPLATE_CAPACITY_AUDIT = declarations.site_chain(
    "engineering",
    "nameplate_capacity_audit",
    ("int:declared_kw", "int:nameplate_kw", "day:audited_on", "text:plate_ref"),
    ("booked", "verified", "closed"),
)

EXPORT_CAPACITY_TEST = declarations.site_chain(
    "engineering",
    "export_capacity_test",
    ("int:export_kw", "int:connection_kw", "day:tested_on", "bp:headroom_bp"),
    ("scheduled", "passed", "closed"),
)

AVAILABILITY_CAPACITY_CLAIM = declarations.chain(
    "commercial",
    name="availability_capacity_claim",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "bp:available_bp",
        "bp:contracted_bp",
        "day:claimed_on",
        "cents:claim_cents",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("customer_id", "available_bp"),
    summary_fields=("customer_id", "available_bp", "contracted_bp", "claimed_on"),
    unique_fields=("customer_id", "claimed_on"),
)

CURTAILMENT_CAPACITY_NOTICE = declarations.site_chain(
    "ops",
    "curtailment_capacity_notice",
    ("int:curtailed_kw", "int:instructed_kw", "day:noticed_on", "text:operator_ref"),
    ("issued", "acknowledged", "closed"),
)

CAPACITY_UPGRADE_PLAN = declarations.site_chain(
    "engineering",
    "capacity_upgrade_plan",
    ("int:added_kw", "int:planned_kw", "day:due_on", "cents:upgrade_cents"),
    ("open", "completed", "closed"),
)

INVERTER_LOADING_BALANCE = declarations.site_chain(
    "engineering",
    "inverter_loading_balance",
    ("int:dc_kw", "int:dc_limit_kw", "day:balanced_on", "int:string_count"),
    ("draft", "accepted", "applied"),
)

CAPACITY_FACTOR_REVIEW = declarations.site_chain(
    "finance",
    "capacity_factor_review",
    ("bp:factor_bp", "bp:forecast_bp", "day:reviewed_on", "cents:revenue_cents"),
    ("draft", "accepted", "filed"),
)

GRID_CAPACITY_RESERVATION = declarations.site_chain(
    "commercial",
    "grid_capacity_reservation",
    ("int:reserved_kw", "int:offered_kw", "day:reserved_on", "cents:reservation_cents"),
    ("requested", "confirmed", "closed"),
)

PEAK_CAPACITY_DISPATCH = declarations.site_chain(
    "ops",
    "peak_capacity_dispatch",
    ("int:dispatched_kw", "int:committed_kw", "day:dispatched_on", "text:market_ref"),
    ("scheduled", "delivered", "closed"),
)

CAPACITY_SHORTFALL_NOTICE = declarations.site_chain(
    "ops",
    "capacity_shortfall_notice",
    ("int:shortfall_kw", "int:tolerance_kw", "day:notified_on", "bp:surcharge_bp"),
    ("issued", "reviewed", "closed"),
)

ENTITIES = (
    NAMEPLATE_CAPACITY_AUDIT,
    EXPORT_CAPACITY_TEST,
    AVAILABILITY_CAPACITY_CLAIM,
    CURTAILMENT_CAPACITY_NOTICE,
    CAPACITY_UPGRADE_PLAN,
    INVERTER_LOADING_BALANCE,
    CAPACITY_FACTOR_REVIEW,
    GRID_CAPACITY_RESERVATION,
    PEAK_CAPACITY_DISPATCH,
    CAPACITY_SHORTFALL_NOTICE,
)
