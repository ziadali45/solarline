"""
Seismic operations workflows: Anchorage checks, racking reviews and post-event
inspections keep arrays secured.
"""

from __future__ import annotations

from solarline import workflow

verify_anchorage_check = workflow.gate(
    "engineering.manage",
    "anchorage_check",
    "planned",
    "verified",
    lambda row: int(row["anchors_loose"]) > int(row["anchors_checked"]),
    "loose_anchors_over",
    "loose anchors above anchors checked",
)

accept_racking_seismic_review = workflow.gate(
    "engineering.manage",
    "racking_seismic_review",
    "draft",
    "accepted",
    lambda row: int(row["capacity_bp"]) < int(row["demand_bp"]),
    "seismic_capacity_short",
    "seismic capacity below design demand",
)

pass_post_event_inspection = workflow.gate(
    "ops.manage",
    "post_event_inspection",
    "booked",
    "passed",
    lambda row: int(row["rows_damaged"]) > int(row["rows_inspected"]),
    "damaged_rows_over",
    "damaged rows above rows inspected",
)

complete_anchor_retorque = workflow.gate(
    "ops.manage",
    "anchor_retorque",
    "open",
    "completed",
    lambda row: int(row["anchors_torqued"]) < int(row["anchors_due"]),
    "retorque_short",
    "anchors torqued below those due",
)

review_foundation_movement_survey = workflow.gate(
    "engineering.manage",
    "foundation_movement_survey",
    "booked",
    "reviewed",
    lambda row: int(row["movement_mm"]) > int(row["movement_limit_mm"]),
    "movement_over_limit",
    "foundation movement above the limit",
)
