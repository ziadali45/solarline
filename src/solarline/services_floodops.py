"""
Flood operations workflows: Drainage checks, bund inspections and flood plans keep water
away from kit.
"""

from __future__ import annotations

from solarline import workflow

verify_drainage_check = workflow.gate(
    "ops.manage",
    "drainage_check",
    "planned",
    "verified",
    lambda row: int(row["channels_blocked"]) > int(row["channels_checked"]),
    "blocked_channels_over",
    "blocked channels above channels checked",
)

pass_bund_inspection = workflow.gate(
    "engineering.manage",
    "bund_inspection",
    "scheduled",
    "passed",
    lambda row: int(row["bund_volume_l"]) < int(row["required_volume_l"]),
    "bund_too_small",
    "bund volume below required containment",
)

accept_flood_plan_review = workflow.gate(
    "ops.manage",
    "flood_plan_review",
    "draft",
    "accepted",
    lambda row: int(row["actions_done"]) < int(row["actions_required"]),
    "flood_plan_incomplete",
    "flood plan actions incomplete",
)

complete_culvert_clearance = workflow.gate(
    "ops.manage",
    "culvert_clearance",
    "open",
    "completed",
    lambda row: int(row["culverts_cleared"]) < int(row["culverts_due"]),
    "culvert_clearance_short",
    "culverts cleared below those due",
)

verify_water_level_sensor_check = workflow.gate(
    "engineering.manage",
    "water_level_sensor_check",
    "planned",
    "verified",
    lambda row: int(row["sensors_faulty"]) > int(row["sensors_checked"]),
    "faulty_sensors_over",
    "faulty sensors above sensors checked",
)
