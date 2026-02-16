"""
Vegetation operations workflows: Mowing, grazing and shading surveys keep growth clear
of the arrays.
"""

from __future__ import annotations

from solarline import workflow

complete_array_mowing_round = workflow.gate(
    "ops.manage",
    "array_mowing_round",
    "scheduled",
    "completed",
    lambda row: int(row["hectares_mown"]) < int(row["hectares_planned"]),
    "mowing_round_short",
    "hectares mown below hectares planned",
)

confirm_sheep_grazing_rotation = workflow.gate(
    "commercial.manage",
    "sheep_grazing_rotation",
    "planned",
    "confirmed",
    lambda row: int(row["ewes_grazing"]) < int(row["ewes_agreed"]),
    "grazing_flock_short",
    "ewes grazing below the agreed flock",
)

record_herbicide_application_record = workflow.gate(
    "ops.manage",
    "herbicide_application_record",
    "drafted",
    "recorded",
    lambda row: int(row["litres_applied"]) > int(row["litres_permitted"]),
    "herbicide_over_permit",
    "herbicide applied above the permitted litres",
)

review_vegetation_shading_survey = workflow.gate(
    "engineering.manage",
    "vegetation_shading_survey",
    "booked",
    "reviewed",
    lambda row: int(row["shading_loss_bp"]) > int(row["shading_allowance_bp"]),
    "vegetation_shading_over",
    "vegetation shading loss above the allowance",
)

verify_firebreak_clearance = workflow.gate(
    "ops.manage",
    "firebreak_clearance",
    "open",
    "verified",
    lambda row: int(row["firebreak_metres"]) < int(row["firebreak_required_m"]),
    "firebreak_clearance_short",
    "firebreak metres cleared below those required",
)

eradicate_invasive_species_treatment = workflow.gate(
    "engineering.manage",
    "invasive_species_treatment",
    "open",
    "eradicated",
    lambda row: int(row["plants_treated"]) < int(row["plants_found"]),
    "invasive_treatment_short",
    "invasive plants treated below plants found",
)

complete_hedgerow_trimming = workflow.gate(
    "ops.manage",
    "hedgerow_trimming",
    "scheduled",
    "completed",
    lambda row: int(row["hedge_metres_trimmed"]) < int(row["hedge_metres_due"]),
    "hedgerow_trimming_short",
    "hedgerow metres trimmed below those due",
)

pass_tree_canopy_assessment = workflow.gate(
    "engineering.manage",
    "tree_canopy_assessment",
    "booked",
    "passed",
    lambda row: int(row["canopy_height_cm"]) > int(row["canopy_limit_cm"]),
    "canopy_over_limit",
    "tree canopy height above the limit",
)

accept_ground_cover_sowing = workflow.gate(
    "ops.manage",
    "ground_cover_sowing",
    "draft",
    "accepted",
    lambda row: int(row["cover_established_bp"]) < int(row["cover_target_bp"]),
    "ground_cover_short",
    "ground cover established below target",
)

certify_erosion_control_works = workflow.gate(
    "engineering.manage",
    "erosion_control_works",
    "open",
    "certified",
    lambda row: int(row["gullies_repaired"]) < int(row["gullies_identified"]),
    "erosion_works_short",
    "gullies repaired below gullies identified",
)
