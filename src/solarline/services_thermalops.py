"""
Thermal operations workflows: Thermal scans, cooling checks and heat derating keep hot
spots found early.
"""

from __future__ import annotations

from solarline import workflow

review_thermal_scan = workflow.gate(
    "engineering.manage",
    "thermal_scan",
    "booked",
    "reviewed",
    lambda row: int(row["hotspots"]) > int(row["hotspot_limit"]),
    "hotspots_over_limit",
    "hot spots above the review limit",
)

verify_cooling_check = workflow.gate(
    "ops.manage",
    "cooling_check",
    "scheduled",
    "verified",
    lambda row: int(row["airflow_bp"]) < int(row["minimum_airflow_bp"]),
    "airflow_below_minimum",
    "airflow below the cooling minimum",
)

accept_heat_derating_review = workflow.gate(
    "engineering.manage",
    "heat_derating_review",
    "draft",
    "accepted",
    lambda row: int(row["derating_bp"]) > int(row["derating_limit_bp"]),
    "derating_over_limit",
    "heat derating above the accepted limit",
)

pass_junction_box_inspection = workflow.gate(
    "ops.manage",
    "junction_box_inspection",
    "planned",
    "passed",
    lambda row: int(row["boxes_failed"]) > int(row["boxes_checked"]),
    "failed_boxes_over_checked",
    "failed junction boxes above boxes checked",
)

verify_thermal_remediation = workflow.gate(
    "ops.manage",
    "thermal_remediation",
    "open",
    "verified",
    lambda row: int(row["actions_done"]) < int(row["actions_required"]),
    "remediation_incomplete",
    "thermal remediation actions incomplete",
)
