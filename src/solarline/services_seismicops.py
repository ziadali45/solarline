"""Seismic operations workflows: Anchorage checks, racking reviews and post-event
inspections keep arrays secured."""

from __future__ import annotations

from solarline import workflow

verify_anchorage_check = workflow.field_gate(
    "engineering.manage anchorage_check planned verified anchors_loose > "
    "anchors_checked loose_anchors_over|loose anchors above anchors checked"
)

accept_racking_seismic_review = workflow.field_gate(
    "engineering.manage racking_seismic_review draft accepted capacity_bp < "
    "demand_bp seismic_capacity_short|seismic capacity below design demand"
)

pass_post_event_inspection = workflow.field_gate(
    "ops.manage post_event_inspection booked passed rows_damaged > "
    "rows_inspected damaged_rows_over|damaged rows above rows inspected"
)

complete_anchor_retorque = workflow.field_gate(
    "ops.manage anchor_retorque open completed anchors_torqued < anchors_due "
    "retorque_short|anchors torqued below those due"
)

review_foundation_movement_survey = workflow.field_gate(
    "engineering.manage foundation_movement_survey booked reviewed movement_mm > "
    "movement_limit_mm movement_over_limit|foundation movement above the limit"
)
