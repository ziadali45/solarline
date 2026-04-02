"""
Ancillary service operations: Frequency response, reactive support and voltage control
keep grid services delivered.
"""

from __future__ import annotations

from solarline import declarations

FREQUENCY_RESPONSE_DELIVERY = declarations.chain(
    "ops",
    name="frequency_response_delivery",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:response_kw",
        "int:contracted_kw",
        "day:delivered_on",
        "bp:accuracy_bp",
    ),
    states=("scheduled", "delivered", "closed"),
    readonly_fields=("site_id", "response_kw"),
    summary_fields=("site_id", "response_kw", "contracted_kw", "delivered_on"),
    unique_fields=("site_id", "delivered_on"),
)

REACTIVE_POWER_SUPPORT = declarations.chain(
    "engineering",
    name="reactive_power_support",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:kvar_supplied",
        "int:kvar_required",
        "day:supplied_on",
        "text:feeder_ref",
    ),
    states=("requested", "supplied", "closed"),
    readonly_fields=("site_id", "kvar_supplied"),
    summary_fields=("site_id", "kvar_supplied", "kvar_required", "supplied_on"),
    unique_fields=("site_id", "supplied_on"),
)

VOLTAGE_CONTROL_SERVICE = declarations.chain(
    "engineering",
    name="voltage_control_service",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:deviation_bp",
        "bp:deviation_limit_bp",
        "day:controlled_on",
        "int:tap_changes",
    ),
    states=("scheduled", "verified", "closed"),
    readonly_fields=("site_id", "deviation_bp"),
    summary_fields=("site_id", "deviation_bp", "deviation_limit_bp", "controlled_on"),
    unique_fields=("site_id", "controlled_on"),
)

BLACK_START_DRILL = declarations.chain(
    "ops",
    name="black_start_drill",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:start_seconds",
        "int:start_limit_seconds",
        "day:drilled_on",
        "text:genset_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "start_seconds"),
    summary_fields=("site_id", "start_seconds", "start_limit_seconds", "drilled_on"),
    unique_fields=("site_id", "drilled_on"),
)

INERTIA_EMULATION_SETTING = declarations.chain(
    "engineering",
    name="inertia_emulation_setting",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:emulated_bp",
        "bp:required_bp",
        "day:set_on",
        "text:inverter_ref",
    ),
    states=("draft", "applied", "closed"),
    readonly_fields=("site_id", "emulated_bp"),
    summary_fields=("site_id", "emulated_bp", "required_bp", "set_on"),
    unique_fields=("site_id", "set_on"),
)

ANCILLARY_SERVICE_OFFER = declarations.chain(
    "commercial",
    name="ancillary_service_offer",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:offered_mw",
        "int:cap_mw",
        "day:offered_on",
        "cents:offer_cents",
    ),
    states=("draft", "submitted", "closed"),
    readonly_fields=("site_id", "offered_mw"),
    summary_fields=("site_id", "offered_mw", "cap_mw", "offered_on"),
    unique_fields=("site_id", "offered_on"),
)

FAST_FREQUENCY_RESERVE = declarations.chain(
    "ops",
    name="fast_frequency_reserve",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:deployed_kw",
        "int:instructed_kw",
        "day:deployed_on",
        "int:response_seconds",
    ),
    states=("armed", "deployed", "closed"),
    readonly_fields=("site_id", "deployed_kw"),
    summary_fields=("site_id", "deployed_kw", "instructed_kw", "deployed_on"),
    unique_fields=("site_id", "deployed_on"),
)

POWER_FACTOR_CORRECTION = declarations.chain(
    "engineering",
    name="power_factor_correction",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:power_factor_bp",
        "bp:minimum_factor_bp",
        "day:corrected_on",
        "int:capacitor_steps",
    ),
    states=("scheduled", "verified", "closed"),
    readonly_fields=("site_id", "power_factor_bp"),
    summary_fields=("site_id", "power_factor_bp", "minimum_factor_bp", "corrected_on"),
    unique_fields=("site_id", "corrected_on"),
)

ANCILLARY_REVENUE_SETTLEMENT = declarations.chain(
    "finance",
    name="ancillary_revenue_settlement",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "cents:settled_cents",
        "cents:invoiced_cents",
        "day:settled_on",
        "text:statement_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("customer_id", "settled_cents"),
    summary_fields=("customer_id", "settled_cents", "invoiced_cents", "settled_on"),
    unique_fields=("customer_id", "settled_on"),
)

GRID_SUPPORT_DISPATCH = declarations.chain(
    "ops",
    name="grid_support_dispatch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:support_kw",
        "int:requested_kw",
        "day:due_on",
        "cents:dispatch_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "support_kw"),
    summary_fields=("site_id", "support_kw", "requested_kw", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    FREQUENCY_RESPONSE_DELIVERY,
    REACTIVE_POWER_SUPPORT,
    VOLTAGE_CONTROL_SERVICE,
    BLACK_START_DRILL,
    INERTIA_EMULATION_SETTING,
    ANCILLARY_SERVICE_OFFER,
    FAST_FREQUENCY_RESERVE,
    POWER_FACTOR_CORRECTION,
    ANCILLARY_REVENUE_SETTLEMENT,
    GRID_SUPPORT_DISPATCH,
)
