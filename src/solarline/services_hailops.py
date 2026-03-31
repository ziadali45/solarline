"""Hail operations workflows: Hail assessments, glass checks and protection reviews keep
storm damage priced."""

from __future__ import annotations

from solarline import workflow

review_hail_assessment = workflow.field_gate(
    "engineering.manage hail_assessment booked reviewed modules_cracked > "
    "modules_checked cracked_modules_over|cracked modules above modules checked"
)

verify_glass_integrity_check = workflow.field_gate(
    "ops.manage glass_integrity_check planned verified panels_failed > "
    "panels_tested failed_glass_over|failed panels above panels tested"
)

accept_hail_protection_review = workflow.field_gate(
    "engineering.manage hail_protection_review draft accepted cover_bp < "
    "cover_target_bp hail_cover_short|hail cover below target"
)

complete_cracked_module_swap = workflow.field_gate(
    "ops.manage cracked_module_swap open completed modules_swapped < modules_due "
    "module_swap_short|modules swapped below those due"
)

verify_hail_sensor_check = workflow.field_gate(
    "engineering.manage hail_sensor_check planned verified hail_sensors_faulty > "
    "hail_sensors_checked hail_hail_sensors_faulty_over|faulty hail sensors "
    "above sensors checked"
)
