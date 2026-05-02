"""
Flood operations: Drainage checks, bund inspections and flood plans keep water away from
kit.
"""

from __future__ import annotations

from solarline import declarations

DRAINAGE_CHECK = declarations.chain(
    "ops",
    name="drainage_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:channels_checked",
        "int:channels_blocked",
        "day:checked_on",
        "text:route_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "channels_checked"),
    summary_fields=("site_id", "channels_checked", "channels_blocked", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

BUND_INSPECTION = declarations.chain(
    "engineering",
    name="bund_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:bund_volume_l",
        "int:required_volume_l",
        "day:inspected_on",
        "text:bund_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "bund_volume_l"),
    summary_fields=("site_id", "bund_volume_l", "required_volume_l", "inspected_on"),
    unique_fields=("site_id", "inspected_on"),
)

FLOOD_PLAN_REVIEW = declarations.chain(
    "ops",
    name="flood_plan_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:actions_done",
        "int:actions_required",
        "day:reviewed_on",
        "text:plan_ref",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "actions_done"),
    summary_fields=("site_id", "actions_done", "actions_required", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

CULVERT_CLEARANCE = declarations.chain(
    "ops",
    name="culvert_clearance",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:culverts_cleared",
        "int:culverts_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "culverts_cleared"),
    summary_fields=("site_id", "culverts_cleared", "culverts_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

WATER_LEVEL_SENSOR_CHECK = declarations.chain(
    "engineering",
    name="water_level_sensor_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:sensors_checked",
        "int:sensors_faulty",
        "day:checked_on",
        "bp:availability_bp",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "sensors_checked"),
    summary_fields=("site_id", "sensors_checked", "sensors_faulty", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

ENTITIES = (
    DRAINAGE_CHECK,
    BUND_INSPECTION,
    FLOOD_PLAN_REVIEW,
    CULVERT_CLEARANCE,
    WATER_LEVEL_SENSOR_CHECK,
)
