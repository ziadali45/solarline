"""
Weather resilience workflows: Snow, wind and hail loads are assessed against the
mounting, and storm damage is inspected before re-energising.
"""

from __future__ import annotations

from solarline import workflow

issue_snow_assessment = workflow.gate(
    "engineering.manage",
    "snow_load_assessment",
    "draft",
    "issued",
    lambda row: (
        int(row["design_snow_kg_m2"]) * int(row["drift_factor_bp"])
        > int(row["module_rating_kg_m2"]) * 10000
    ),
    "snow_over_rating",
    "drifted snow load exceeds module rating",
)

pass_wind_uplift = workflow.gate(
    "engineering.manage",
    "wind_uplift_test",
    "performed",
    "passed",
    lambda row: int(row["applied_pa"]) < int(row["design_pa"]) or int(row["clamp_failures"]) > 0,
    "wind_uplift_failed",
    "test pressure under design or clamps failed",
)

verify_hail_resistance = workflow.gate(
    "engineering.manage",
    "hail_resistance_record",
    "recorded",
    "verified",
    lambda row: int(row["stone_mm"]) < int(row["required_mm"]) or int(row["cracked_cells"]) > 0,
    "hail_resistance_failed",
    "stone under required size or cells cracked",
)

clear_storm_damage = workflow.gate(
    "ops.manage",
    "storm_damage_inspection",
    "inspected",
    "cleared",
    lambda row: int(row["damaged_modules"]) > 0 and int(row["isolated_strings"]) == 0,
    "storm_damage_not_isolated",
    "damaged modules cleared without isolating strings",
)
