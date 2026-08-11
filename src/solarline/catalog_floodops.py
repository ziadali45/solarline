"""
Flood operations: Drainage checks, bund inspections and flood plans keep water away from
kit.
"""

from __future__ import annotations

from solarline import declarations

DRAINAGE_CHECK = declarations.site_chain(
    "ops",
    "drainage_check",
    ("int:channels_checked", "int:channels_blocked", "day:checked_on", "text:route_ref"),
    ("planned", "verified", "closed"),
)

BUND_INSPECTION = declarations.site_chain(
    "engineering",
    "bund_inspection",
    ("int:bund_volume_l", "int:required_volume_l", "day:inspected_on", "text:bund_ref"),
    ("scheduled", "passed", "closed"),
)

FLOOD_PLAN_REVIEW = declarations.site_chain(
    "ops",
    "flood_plan_review",
    ("int:actions_done", "int:actions_required", "day:reviewed_on", "text:plan_ref"),
    ("draft", "accepted", "filed"),
)

CULVERT_CLEARANCE = declarations.site_chain(
    "ops",
    "culvert_clearance",
    ("int:culverts_cleared", "int:culverts_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

WATER_LEVEL_SENSOR_CHECK = declarations.site_chain(
    "engineering",
    "water_level_sensor_check",
    ("int:sensors_checked", "int:sensors_faulty", "day:checked_on", "bp:availability_bp"),
    ("planned", "verified", "closed"),
)

ENTITIES = (
    DRAINAGE_CHECK,
    BUND_INSPECTION,
    FLOOD_PLAN_REVIEW,
    CULVERT_CLEARANCE,
    WATER_LEVEL_SENSOR_CHECK,
)
