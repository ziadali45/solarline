"""
Wind operations: Anemometer checks, uplift reviews and storm securing keep arrays rated
for wind.
"""

from __future__ import annotations

from solarline import declarations

ANEMOMETER_CHECK = declarations.site_chain(
    "engineering",
    "anemometer_check",
    ("int:reading_error_bp", "int:error_limit_bp", "day:checked_on", "text:sensor_ref"),
    ("planned", "verified", "closed"),
)

UPLIFT_REVIEW = declarations.site_chain(
    "engineering",
    "uplift_review",
    ("bp:resistance_bp", "bp:uplift_demand_bp", "day:reviewed_on", "text:zone_ref"),
    ("draft", "accepted", "filed"),
)

STORM_SECURING = declarations.site_chain(
    "ops",
    "storm_securing",
    ("int:items_secured", "int:items_required", "day:due_on", "text:storm_ref"),
    ("open", "verified", "closed"),
)

WIND_DAMAGE_SURVEY = declarations.site_chain(
    "ops",
    "wind_damage_survey",
    ("int:panels_checked", "int:panels_damaged", "day:surveyed_on", "int:gust_kmh"),
    ("booked", "reviewed", "closed"),
)

CLAMP_REPLACEMENT = declarations.site_chain(
    "ops",
    "clamp_replacement",
    ("int:clamps_replaced", "int:clamps_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    ANEMOMETER_CHECK,
    UPLIFT_REVIEW,
    STORM_SECURING,
    WIND_DAMAGE_SURVEY,
    CLAMP_REPLACEMENT,
)
