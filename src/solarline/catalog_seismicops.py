"""
Seismic operations: Anchorage checks, racking reviews and post-event inspections keep
arrays secured.
"""

from __future__ import annotations

from solarline import declarations

ANCHORAGE_CHECK = declarations.chain(
    "engineering",
    name="anchorage_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:anchors_checked",
        "int:anchors_loose",
        "day:checked_on",
        "text:zone_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "anchors_checked"),
    summary_fields=("site_id", "anchors_checked", "anchors_loose", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

RACKING_SEISMIC_REVIEW = declarations.chain(
    "engineering",
    name="racking_seismic_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:capacity_bp",
        "bp:demand_bp",
        "day:reviewed_on",
        "text:standard_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "capacity_bp"),
    summary_fields=("site_id", "capacity_bp", "demand_bp", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

POST_EVENT_INSPECTION = declarations.chain(
    "ops",
    name="post_event_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:rows_inspected",
        "int:rows_damaged",
        "day:inspected_on",
        "int:magnitude_milli",
    ),
    states=("booked", "passed", "closed"),
    readonly_fields=("site_id", "rows_inspected"),
    summary_fields=("site_id", "rows_inspected", "rows_damaged", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

ANCHOR_RETORQUE = declarations.chain(
    "ops",
    name="anchor_retorque",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:anchors_torqued",
        "int:anchors_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "anchors_torqued"),
    summary_fields=("site_id", "anchors_torqued", "anchors_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

FOUNDATION_MOVEMENT_SURVEY = declarations.chain(
    "engineering",
    name="foundation_movement_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:movement_mm",
        "int:movement_limit_mm",
        "day:surveyed_on",
        "text:survey_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "movement_mm"),
    summary_fields=("site_id", "movement_mm", "movement_limit_mm", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

ENTITIES = (
    ANCHORAGE_CHECK,
    RACKING_SEISMIC_REVIEW,
    POST_EVENT_INSPECTION,
    ANCHOR_RETORQUE,
    FOUNDATION_MOVEMENT_SURVEY,
)
