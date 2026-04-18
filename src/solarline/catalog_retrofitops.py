"""
Retrofit operations: Optimizer, inverter and storage retrofits lift output from arrays
already in the ground.
"""

from __future__ import annotations

from solarline import declarations

OPTIMIZER_RETROFIT_BATCH = declarations.chain(
    "ops",
    name="optimizer_retrofit_batch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:optimizers_fitted",
        "int:modules_targeted",
        "day:fitted_on",
        "cents:optimizer_cost_cents",
    ),
    states=("scheduled", "installed", "closed"),
    readonly_fields=("site_id", "optimizers_fitted"),
    summary_fields=("site_id", "optimizers_fitted", "modules_targeted", "fitted_on"),
    unique_fields=("site_id", "fitted_on"),
)

INVERTER_UPGRADE_RECORD = declarations.chain(
    "engineering",
    name="inverter_upgrade_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:upgraded_capacity_kw",
        "int:legacy_capacity_kw",
        "day:upgraded_on",
        "text:inverter_model_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "upgraded_capacity_kw"),
    summary_fields=("site_id", "upgraded_capacity_kw", "legacy_capacity_kw", "upgraded_on"),
    unique_fields=("site_id", "upgraded_on"),
)

BIFACIAL_PANEL_RETROFIT = declarations.chain(
    "ops",
    name="bifacial_panel_retrofit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:bifacial_panels_fitted",
        "int:monofacial_panels_removed",
        "day:swapped_on",
        "bp:rear_gain_bp",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "bifacial_panels_fitted"),
    summary_fields=("site_id", "bifacial_panels_fitted", "monofacial_panels_removed", "swapped_on"),
    unique_fields=("site_id", "swapped_on"),
)

TRACKER_CONTROLLER_RETROFIT = declarations.chain(
    "ops",
    name="tracker_controller_retrofit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:controllers_replaced",
        "int:controllers_surveyed",
        "day:replaced_on",
        "bp:tracking_accuracy_bp",
    ),
    states=("planned", "commissioned", "closed"),
    readonly_fields=("site_id", "controllers_replaced"),
    summary_fields=("site_id", "controllers_replaced", "controllers_surveyed", "replaced_on"),
    unique_fields=("site_id", "replaced_on"),
)

MONITORING_GATEWAY_RETROFIT = declarations.chain(
    "engineering",
    name="monitoring_gateway_retrofit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:gateways_online",
        "int:gateways_installed",
        "day:validated_on",
        "text:firmware_ref",
    ),
    states=("planned", "validated", "closed"),
    readonly_fields=("site_id", "gateways_online"),
    summary_fields=("site_id", "gateways_online", "gateways_installed", "validated_on"),
    unique_fields=("site_id", "validated_on"),
)

BATTERY_STORAGE_RETROFIT = declarations.chain(
    "commercial",
    name="battery_storage_retrofit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:storage_kwh_added",
        "int:storage_kwh_designed",
        "day:energised_on",
        "cents:storage_retrofit_cost_cents",
    ),
    states=("installed", "energised", "closed"),
    readonly_fields=("site_id", "storage_kwh_added"),
    summary_fields=("site_id", "storage_kwh_added", "storage_kwh_designed", "energised_on"),
    unique_fields=("site_id", "energised_on"),
)

DC_COMBINER_REWIRING = declarations.chain(
    "engineering",
    name="dc_combiner_rewiring",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:combiners_rewired",
        "int:combiners_surveyed",
        "day:rewired_on",
        "int:strings_reterminated",
    ),
    states=("open", "rewired", "closed"),
    readonly_fields=("site_id", "combiners_rewired"),
    summary_fields=("site_id", "combiners_rewired", "combiners_surveyed", "rewired_on"),
    unique_fields=("site_id", "rewired_on"),
)

ROOF_RAIL_REINFORCEMENT = declarations.chain(
    "ops",
    name="roof_rail_reinforcement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:rails_strengthened",
        "int:rails_assessed",
        "day:strengthened_on",
        "cents:rail_steel_cost_cents",
    ),
    states=("open", "reinforced", "closed"),
    readonly_fields=("site_id", "rails_strengthened"),
    summary_fields=("site_id", "rails_strengthened", "rails_assessed", "strengthened_on"),
    unique_fields=("site_id", "strengthened_on"),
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
