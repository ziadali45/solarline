"""
Hail operations workflows: Hail assessments, glass checks and protection reviews keep
storm damage priced.
"""

from __future__ import annotations

from solarline import workflow

review_hail_assessment = workflow.gate(
    "engineering.manage",
    "hail_assessment",
    "booked",
    "reviewed",
    lambda row: int(row["modules_cracked"]) > int(row["modules_checked"]),
    "cracked_modules_over",
    "cracked modules above modules checked",
)

verify_glass_integrity_check = workflow.gate(
    "ops.manage",
    "glass_integrity_check",
    "planned",
    "verified",
    lambda row: int(row["panels_failed"]) > int(row["panels_tested"]),
    "failed_glass_over",
    "failed panels above panels tested",
)

accept_hail_protection_review = workflow.gate(
    "engineering.manage",
    "hail_protection_review",
    "draft",
    "accepted",
    lambda row: int(row["cover_bp"]) < int(row["cover_target_bp"]),
    "hail_cover_short",
    "hail cover below target",
)

complete_cracked_module_swap = workflow.gate(
    "ops.manage",
    "cracked_module_swap",
    "open",
    "completed",
    lambda row: int(row["modules_swapped"]) < int(row["modules_due"]),
    "module_swap_short",
    "modules swapped below those due",
)

verify_hail_sensor_check = workflow.gate(
    "engineering.manage",
    "hail_sensor_check",
    "planned",
    "verified",
    lambda row: int(row["hail_sensors_faulty"]) > int(row["hail_sensors_checked"]),
    "hail_hail_sensors_faulty_over",
    "faulty hail sensors above sensors checked",
)
