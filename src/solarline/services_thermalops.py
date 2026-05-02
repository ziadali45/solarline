"""Thermal operations workflows: Thermal scans, cooling checks and heat derating keep hot
spots found early."""

from __future__ import annotations

from solarline import workflow

review_thermal_scan = workflow.field_gate(
    "engineering.manage thermal_scan booked reviewed hotspots > hotspot_limit "
    "hotspots_over_limit|hot spots above the review limit"
)

verify_cooling_check = workflow.field_gate(
    "ops.manage cooling_check scheduled verified airflow_bp < minimum_airflow_bp "
    "airflow_below_minimum|airflow below the cooling minimum"
)

accept_heat_derating_review = workflow.field_gate(
    "engineering.manage heat_derating_review draft accepted derating_bp > "
    "derating_limit_bp derating_over_limit|heat derating above the accepted "
    "limit"
)

pass_junction_box_inspection = workflow.field_gate(
    "ops.manage junction_box_inspection planned passed boxes_failed > "
    "boxes_checked failed_boxes_over_checked|failed junction boxes above boxes "
    "checked"
)

verify_thermal_remediation = workflow.field_gate(
    "ops.manage thermal_remediation open verified actions_done < "
    "actions_required remediation_incomplete|thermal remediation actions "
    "incomplete"
)
