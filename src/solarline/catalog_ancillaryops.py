"""
Ancillary service operations: Frequency response, reactive support and voltage control
keep grid services delivered.
"""

from __future__ import annotations

from solarline import declarations

FREQUENCY_RESPONSE_DELIVERY = declarations.site_chain(
    "ops",
    "frequency_response_delivery",
    ("int:response_kw", "int:contracted_kw", "day:delivered_on", "bp:accuracy_bp"),
    ("scheduled", "delivered", "closed"),
)

REACTIVE_POWER_SUPPORT = declarations.site_chain(
    "engineering",
    "reactive_power_support",
    ("int:kvar_supplied", "int:kvar_required", "day:supplied_on", "text:feeder_ref"),
    ("requested", "supplied", "closed"),
)

VOLTAGE_CONTROL_SERVICE = declarations.site_chain(
    "engineering",
    "voltage_control_service",
    ("bp:deviation_bp", "bp:deviation_limit_bp", "day:controlled_on", "int:tap_changes"),
    ("scheduled", "verified", "closed"),
)

BLACK_START_DRILL = declarations.site_chain(
    "ops",
    "black_start_drill",
    ("int:start_seconds", "int:start_limit_seconds", "day:drilled_on", "text:genset_ref"),
    ("scheduled", "passed", "closed"),
)

INERTIA_EMULATION_SETTING = declarations.site_chain(
    "engineering",
    "inertia_emulation_setting",
    ("bp:emulated_bp", "bp:required_bp", "day:set_on", "text:inverter_ref"),
    ("draft", "applied", "closed"),
)

ANCILLARY_SERVICE_OFFER = declarations.site_chain(
    "commercial",
    "ancillary_service_offer",
    ("int:offered_mw", "int:cap_mw", "day:offered_on", "cents:offer_cents"),
    ("draft", "submitted", "closed"),
)

FAST_FREQUENCY_RESERVE = declarations.site_chain(
    "ops",
    "fast_frequency_reserve",
    ("int:deployed_kw", "int:instructed_kw", "day:deployed_on", "int:response_seconds"),
    ("armed", "deployed", "closed"),
)

POWER_FACTOR_CORRECTION = declarations.site_chain(
    "engineering",
    "power_factor_correction",
    ("bp:power_factor_bp", "bp:minimum_factor_bp", "day:corrected_on", "int:capacitor_steps"),
    ("scheduled", "verified", "closed"),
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

GRID_SUPPORT_DISPATCH = declarations.site_chain(
    "ops",
    "grid_support_dispatch",
    ("int:support_kw", "int:requested_kw", "day:due_on", "cents:dispatch_cents"),
    ("open", "completed", "closed"),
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
