"""Flood operations workflows: Drainage checks, bund inspections and flood plans keep water
away from kit."""

from __future__ import annotations

from solarline import workflow

verify_drainage_check = workflow.field_gate(
    "ops.manage drainage_check planned verified channels_blocked > "
    "channels_checked blocked_channels_over|blocked channels above channels "
    "checked"
)

pass_bund_inspection = workflow.field_gate(
    "engineering.manage bund_inspection scheduled passed bund_volume_l < "
    "required_volume_l bund_too_small|bund volume below required containment"
)

accept_flood_plan_review = workflow.field_gate(
    "ops.manage flood_plan_review draft accepted actions_done < actions_required "
    "flood_plan_incomplete|flood plan actions incomplete"
)

complete_culvert_clearance = workflow.field_gate(
    "ops.manage culvert_clearance open completed culverts_cleared < culverts_due "
    "culvert_clearance_short|culverts cleared below those due"
)

verify_water_level_sensor_check = workflow.field_gate(
    "engineering.manage water_level_sensor_check planned verified sensors_faulty "
    "> sensors_checked faulty_sensors_over|faulty sensors above sensors checked"
)
