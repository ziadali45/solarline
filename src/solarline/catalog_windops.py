"""
Wind operations: Anemometer checks, uplift reviews and storm securing keep arrays rated
for wind.
"""

from __future__ import annotations

from solarline import declarations

ANEMOMETER_CHECK = declarations.chain(
    "engineering",
    name="anemometer_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:reading_error_bp",
        "int:error_limit_bp",
        "day:checked_on",
        "text:sensor_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "reading_error_bp"),
    summary_fields=("site_id", "reading_error_bp", "error_limit_bp", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

UPLIFT_REVIEW = declarations.chain(
    "engineering",
    name="uplift_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:resistance_bp",
        "bp:uplift_demand_bp",
        "day:reviewed_on",
        "text:zone_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "resistance_bp"),
    summary_fields=("site_id", "resistance_bp", "uplift_demand_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

STORM_SECURING = declarations.chain(
    "ops",
    name="storm_securing",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:items_secured",
        "int:items_required",
        "day:due_on",
        "text:storm_ref",
    ),
    states=("open", "verified", "closed"),
    readonly_fields=("site_id", "items_secured"),
    summary_fields=("site_id", "items_secured", "items_required", "due_on"),
    unique_fields=("site_id", "due_on"),
)

WIND_DAMAGE_SURVEY = declarations.chain(
    "ops",
    name="wind_damage_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:panels_checked",
        "int:panels_damaged",
        "day:surveyed_on",
        "int:gust_kmh",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "panels_checked"),
    summary_fields=("site_id", "panels_checked", "panels_damaged", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

CLAMP_REPLACEMENT = declarations.chain(
    "ops",
    name="clamp_replacement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:clamps_replaced",
        "int:clamps_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "clamps_replaced"),
    summary_fields=("site_id", "clamps_replaced", "clamps_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    ANEMOMETER_CHECK,
    UPLIFT_REVIEW,
    STORM_SECURING,
    WIND_DAMAGE_SURVEY,
    CLAMP_REPLACEMENT,
)
