"""
Roofing and mounting substrate workflows: The roof carries the array for decades:
condition, load, penetrations and membrane are surveyed before rails land.
"""

from __future__ import annotations

from solarline import workflow

issue_roof_survey = workflow.gate(
    "engineering.manage",
    "roof_condition_survey",
    "surveyed",
    "issued",
    lambda row: row["verdict"] == "sound" and int(row["remaining_life_years"]) < 15,
    "roof_life_too_short",
    "sound verdict on a roof with under fifteen years left",
)

approve_roof_load = workflow.gate(
    "engineering.manage",
    "roof_load_assessment",
    "checked",
    "approved",
    lambda row: (
        int(row["dead_load_kg_m2"]) + int(row["snow_load_kg_m2"]) > int(row["capacity_kg_m2"])
    ),
    "roof_overloaded",
    "dead plus snow load exceeds stated roof capacity",
)

seal_penetrations = workflow.gate(
    "engineering.manage",
    "penetration_detail",
    "installed",
    "sealed",
    lambda row: int(row["sealed_count"]) < int(row["penetration_count"]),
    "penetrations_unsealed",
    "sealed count below penetration count",
)

close_membrane_inspection = workflow.gate(
    "ops.manage",
    "membrane_inspection",
    "inspected",
    "closed",
    lambda row: int(row["seam_failures"]) > 0,
    "membrane_seams_failed",
    "seam failures stay open until repaired",
)
