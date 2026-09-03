"""
Erosion operations: Erosion surveys, gully repairs and ground cover checks keep soil in
place.
"""

from __future__ import annotations

from solarline import declarations

EROSION_SURVEY_RECORD = declarations.site_chain(
    "engineering",
    "erosion_survey_record",
    ("int:gullies_found", "int:gullies_allowed", "day:surveyed_on", "text:surveyor"),
    ("booked", "reviewed", "closed"),
)

GULLY_REPAIR_BATCH = declarations.site_chain(
    "ops",
    "gully_repair_batch",
    ("int:gullies_repaired", "int:gullies_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

GROUND_COVER_ASSESSMENT = declarations.site_chain(
    "engineering",
    "ground_cover_assessment",
    ("bp:cover_bp", "bp:cover_floor_bp", "day:assessed_on", "text:method"),
    ("draft", "accepted", "filed"),
)

SEDIMENT_FENCE_CHECK = declarations.site_chain(
    "ops",
    "sediment_fence_check",
    ("int:metres_checked", "int:metres_failed", "day:checked_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

TOPSOIL_RESTORATION_RECORD = declarations.site_chain(
    "ops",
    "topsoil_restoration_record",
    ("int:hectares_restored", "int:hectares_planned", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    EROSION_SURVEY_RECORD,
    GULLY_REPAIR_BATCH,
    GROUND_COVER_ASSESSMENT,
    SEDIMENT_FENCE_CHECK,
    TOPSOIL_RESTORATION_RECORD,
)
