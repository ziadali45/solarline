"""
Snow operations: Snow load checks, clearing rounds and melt reviews keep winter yield
honest.
"""

from __future__ import annotations

from solarline import declarations

SNOW_LOAD_REVIEW_RECORD = declarations.site_chain(
    "engineering",
    "snow_load_review_record",
    ("int:load_kg_m2", "int:load_limit_kg_m2", "day:assessed_on", "text:method"),
    ("draft", "accepted", "filed"),
)

SNOW_CLEARING_ROUND = declarations.site_chain(
    "ops",
    "snow_clearing_round",
    ("int:rows_cleared", "int:rows_planned", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ICE_DAM_INSPECTION = declarations.site_chain(
    "ops",
    "ice_dam_inspection",
    ("int:dams_found", "int:dams_allowed", "day:inspected_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

MELTWATER_DRAINAGE_CHECK = declarations.site_chain(
    "ops",
    "meltwater_drainage_check",
    ("int:channels_clear", "int:channels_total", "day:checked_on", "text:route_ref"),
    ("planned", "verified", "closed"),
)

WINTER_YIELD_REVIEW = declarations.site_chain(
    "engineering",
    "winter_yield_review",
    ("bp:yield_bp", "bp:yield_floor_bp", "day:reviewed_on", "int:snow_days"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    SNOW_LOAD_REVIEW_RECORD,
    SNOW_CLEARING_ROUND,
    ICE_DAM_INSPECTION,
    MELTWATER_DRAINAGE_CHECK,
    WINTER_YIELD_REVIEW,
)
