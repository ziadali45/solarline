"""
Snow operations: Snow load checks, clearing rounds and melt reviews keep winter yield
honest.
"""

from __future__ import annotations

from solarline import declarations

SNOW_LOAD_REVIEW_RECORD = declarations.chain(
    "engineering",
    name="snow_load_review_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:load_kg_m2",
        "int:load_limit_kg_m2",
        "day:assessed_on",
        "text:method",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "load_kg_m2"),
    summary_fields=("site_id", "load_kg_m2", "load_limit_kg_m2", "assessed_on"),
    unique_fields=("site_id", "assessed_on"),
)

SNOW_CLEARING_ROUND = declarations.chain(
    "ops",
    name="snow_clearing_round",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:rows_cleared",
        "int:rows_planned",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "rows_cleared"),
    summary_fields=("site_id", "rows_cleared", "rows_planned", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ICE_DAM_INSPECTION = declarations.chain(
    "ops",
    name="ice_dam_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:dams_found",
        "int:dams_allowed",
        "day:inspected_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "dams_found"),
    summary_fields=("site_id", "dams_found", "dams_allowed", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

MELTWATER_DRAINAGE_CHECK = declarations.chain(
    "ops",
    name="meltwater_drainage_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:channels_clear",
        "int:channels_total",
        "day:checked_on",
        "text:route_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "channels_clear"),
    summary_fields=("site_id", "channels_clear", "channels_total", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

WINTER_YIELD_REVIEW = declarations.chain(
    "engineering",
    name="winter_yield_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:yield_bp",
        "bp:yield_floor_bp",
        "day:reviewed_on",
        "int:snow_days",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "yield_bp"),
    summary_fields=("site_id", "yield_bp", "yield_floor_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

ENTITIES = (
    SNOW_LOAD_REVIEW_RECORD,
    SNOW_CLEARING_ROUND,
    ICE_DAM_INSPECTION,
    MELTWATER_DRAINAGE_CHECK,
    WINTER_YIELD_REVIEW,
)
