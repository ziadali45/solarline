"""
Retrofit operations: Optimizer, inverter and storage retrofits lift output from arrays
already in the ground.
"""

from __future__ import annotations

from solarline import declarations

OPTIMIZER_RETROFIT_BATCH = declarations.site_chain(
    "ops",
    "optimizer_retrofit_batch",
    (
        "int:optimizers_fitted",
        "int:modules_targeted",
        "day:fitted_on",
        "cents:optimizer_cost_cents",
    ),
    ("scheduled", "installed", "closed"),
)

INVERTER_UPGRADE_RECORD = declarations.site_chain(
    "engineering",
    "inverter_upgrade_record",
    (
        "int:upgraded_capacity_kw",
        "int:legacy_capacity_kw",
        "day:upgraded_on",
        "text:inverter_model_ref",
    ),
    ("planned", "verified", "closed"),
)

BIFACIAL_PANEL_RETROFIT = declarations.site_chain(
    "ops",
    "bifacial_panel_retrofit",
    (
        "int:bifacial_panels_fitted",
        "int:monofacial_panels_removed",
        "day:swapped_on",
        "bp:rear_gain_bp",
    ),
    ("scheduled", "completed", "closed"),
)

TRACKER_CONTROLLER_RETROFIT = declarations.site_chain(
    "ops",
    "tracker_controller_retrofit",
    (
        "int:controllers_replaced",
        "int:controllers_surveyed",
        "day:replaced_on",
        "bp:tracking_accuracy_bp",
    ),
    ("planned", "commissioned", "closed"),
)

MONITORING_GATEWAY_RETROFIT = declarations.site_chain(
    "engineering",
    "monitoring_gateway_retrofit",
    ("int:gateways_online", "int:gateways_installed", "day:validated_on", "text:firmware_ref"),
    ("planned", "validated", "closed"),
)

BATTERY_STORAGE_RETROFIT = declarations.site_chain(
    "commercial",
    "battery_storage_retrofit",
    (
        "int:storage_kwh_added",
        "int:storage_kwh_designed",
        "day:energised_on",
        "cents:storage_retrofit_cost_cents",
    ),
    ("installed", "energised", "closed"),
)

DC_COMBINER_REWIRING = declarations.site_chain(
    "engineering",
    "dc_combiner_rewiring",
    (
        "int:combiners_rewired",
        "int:combiners_surveyed",
        "day:rewired_on",
        "int:strings_reterminated",
    ),
    ("open", "rewired", "closed"),
)

ROOF_RAIL_REINFORCEMENT = declarations.site_chain(
    "ops",
    "roof_rail_reinforcement",
    (
        "int:rails_strengthened",
        "int:rails_assessed",
        "day:strengthened_on",
        "cents:rail_steel_cost_cents",
    ),
    ("open", "reinforced", "closed"),
)

RETROFIT_COMMISSIONING_TEST = declarations.chain(
    "engineering",
    name="retrofit_commissioning_test",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:commissioning_tests_passed",
        "int:commissioning_tests_required",
        "day:due_on",
        "text:test_engineer_ref",
    ),
    states=("booked", "passed", "closed"),
    readonly_fields=("site_id", "commissioning_tests_passed"),
    summary_fields=(
        "site_id",
        "commissioning_tests_passed",
        "commissioning_tests_required",
        "due_on",
    ),
    unique_fields=("site_id", "due_on"),
)

RETROFIT_YIELD_UPLIFT_REVIEW = declarations.chain(
    "finance",
    name="retrofit_yield_uplift_review",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "bp:yield_uplift_bp",
        "bp:uplift_forecast_bp",
        "day:reviewed_on",
        "cents:extra_revenue_cents",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("customer_id", "yield_uplift_bp"),
    summary_fields=("customer_id", "yield_uplift_bp", "uplift_forecast_bp", "reviewed_on"),
    unique_fields=("customer_id", "reviewed_on"),
)

ENTITIES = (
    OPTIMIZER_RETROFIT_BATCH,
    INVERTER_UPGRADE_RECORD,
    BIFACIAL_PANEL_RETROFIT,
    TRACKER_CONTROLLER_RETROFIT,
    MONITORING_GATEWAY_RETROFIT,
    BATTERY_STORAGE_RETROFIT,
    DC_COMBINER_REWIRING,
    ROOF_RAIL_REINFORCEMENT,
    RETROFIT_COMMISSIONING_TEST,
    RETROFIT_YIELD_UPLIFT_REVIEW,
)
