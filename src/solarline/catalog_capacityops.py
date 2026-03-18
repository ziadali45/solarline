"""
Capacity operations: Nameplate audits, export tests and capacity claims keep declared
megawatts honest.
"""

from __future__ import annotations

from solarline import declarations

NAMEPLATE_CAPACITY_AUDIT = declarations.chain(
    "engineering",
    name="nameplate_capacity_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:declared_kw",
        "int:nameplate_kw",
        "day:audited_on",
        "text:plate_ref",
    ),
    states=("booked", "verified", "closed"),
    readonly_fields=("site_id", "declared_kw"),
    summary_fields=("site_id", "declared_kw", "nameplate_kw", "audited_on"),
    unique_fields=("site_id", "audited_on"),
)

EXPORT_CAPACITY_TEST = declarations.chain(
    "engineering",
    name="export_capacity_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:export_kw",
        "int:connection_kw",
        "day:tested_on",
        "bp:headroom_bp",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "export_kw"),
    summary_fields=("site_id", "export_kw", "connection_kw", "tested_on"),
    unique_fields=("site_id", "tested_on"),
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

CURTAILMENT_CAPACITY_NOTICE = declarations.chain(
    "ops",
    name="curtailment_capacity_notice",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:curtailed_kw",
        "int:instructed_kw",
        "day:noticed_on",
        "text:operator_ref",
    ),
    states=("issued", "acknowledged", "closed"),
    readonly_fields=("site_id", "curtailed_kw"),
    summary_fields=("site_id", "curtailed_kw", "instructed_kw", "noticed_on"),
    unique_fields=("site_id", "noticed_on"),
)

CAPACITY_UPGRADE_PLAN = declarations.chain(
    "engineering",
    name="capacity_upgrade_plan",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:added_kw",
        "int:planned_kw",
        "day:due_on",
        "cents:upgrade_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "added_kw"),
    summary_fields=("site_id", "added_kw", "planned_kw", "due_on"),
    unique_fields=("site_id", "due_on"),
)

INVERTER_LOADING_BALANCE = declarations.chain(
    "engineering",
    name="inverter_loading_balance",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:dc_kw",
        "int:dc_limit_kw",
        "day:balanced_on",
        "int:string_count",
    ),
    states=("draft", "accepted", "applied"),
    readonly_fields=("site_id", "dc_kw"),
    summary_fields=("site_id", "dc_kw", "dc_limit_kw", "balanced_on"),
    unique_fields=("site_id", "balanced_on"),
)

CAPACITY_FACTOR_REVIEW = declarations.chain(
    "finance",
    name="capacity_factor_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:factor_bp",
        "bp:forecast_bp",
        "day:reviewed_on",
        "cents:revenue_cents",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "factor_bp"),
    summary_fields=("site_id", "factor_bp", "forecast_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

GRID_CAPACITY_RESERVATION = declarations.chain(
    "commercial",
    name="grid_capacity_reservation",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:reserved_kw",
        "int:offered_kw",
        "day:reserved_on",
        "cents:reservation_cents",
    ),
    states=("requested", "confirmed", "closed"),
    readonly_fields=("site_id", "reserved_kw"),
    summary_fields=("site_id", "reserved_kw", "offered_kw", "reserved_on"),
    unique_fields=("site_id", "reserved_on"),
)

PEAK_CAPACITY_DISPATCH = declarations.chain(
    "ops",
    name="peak_capacity_dispatch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:dispatched_kw",
        "int:committed_kw",
        "day:dispatched_on",
        "text:market_ref",
    ),
    states=("scheduled", "delivered", "closed"),
    readonly_fields=("site_id", "dispatched_kw"),
    summary_fields=("site_id", "dispatched_kw", "committed_kw", "dispatched_on"),
    unique_fields=("site_id", "dispatched_on"),
)

CAPACITY_SHORTFALL_NOTICE = declarations.chain(
    "ops",
    name="capacity_shortfall_notice",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:shortfall_kw",
        "int:tolerance_kw",
        "day:notified_on",
        "bp:surcharge_bp",
    ),
    states=("issued", "reviewed", "closed"),
    readonly_fields=("site_id", "shortfall_kw"),
    summary_fields=("site_id", "shortfall_kw", "tolerance_kw", "notified_on"),
    unique_fields=("site_id", "notified_on"),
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
