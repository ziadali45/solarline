"""
Seismic operations: Anchorage checks, racking reviews and post-event inspections keep
arrays secured.
"""

from __future__ import annotations

from solarline import declarations

ANCHORAGE_CHECK = declarations.site_chain(
    "engineering",
    "anchorage_check",
    ("int:anchors_checked", "int:anchors_loose", "day:checked_on", "text:zone_ref"),
    ("planned", "verified", "closed"),
)

RACKING_SEISMIC_REVIEW = declarations.site_chain(
    "engineering",
    "racking_seismic_review",
    ("bp:capacity_bp", "bp:demand_bp", "day:reviewed_on", "text:standard_ref"),
    ("draft", "accepted", "filed"),
)

POST_EVENT_INSPECTION = declarations.site_chain(
    "ops",
    "post_event_inspection",
    ("int:rows_inspected", "int:rows_damaged", "day:inspected_on", "int:magnitude_milli"),
    ("booked", "passed", "closed"),
)

ANCHOR_RETORQUE = declarations.site_chain(
    "ops",
    "anchor_retorque",
    ("int:anchors_torqued", "int:anchors_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

FOUNDATION_MOVEMENT_SURVEY = declarations.site_chain(
    "engineering",
    "foundation_movement_survey",
    ("int:movement_mm", "int:movement_limit_mm", "day:surveyed_on", "text:survey_ref"),
    ("booked", "reviewed", "closed"),
)

ENTITIES = (
    ANCHORAGE_CHECK,
    RACKING_SEISMIC_REVIEW,
    POST_EVENT_INSPECTION,
    ANCHOR_RETORQUE,
    FOUNDATION_MOVEMENT_SURVEY,
)
