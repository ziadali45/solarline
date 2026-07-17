"""
Vegetation operations: Mowing, grazing and shading surveys keep growth clear of the
arrays.
"""

from __future__ import annotations

from solarline import declarations

ARRAY_MOWING_ROUND = declarations.site_chain(
    "ops",
    "array_mowing_round",
    ("int:hectares_mown", "int:hectares_planned", "day:due_on", "cents:mowing_cost_cents"),
    ("scheduled", "completed", "closed"),
)

SHEEP_GRAZING_ROTATION = declarations.site_chain(
    "commercial",
    "sheep_grazing_rotation",
    ("int:ewes_grazing", "int:ewes_agreed", "day:rotation_on", "text:paddock_ref"),
    ("planned", "confirmed", "closed"),
)

HERBICIDE_APPLICATION_RECORD = declarations.site_chain(
    "ops",
    "herbicide_application_record",
    ("int:litres_applied", "int:litres_permitted", "day:sprayed_on", "text:chemical_ref"),
    ("drafted", "recorded", "filed"),
)

VEGETATION_SHADING_SURVEY = declarations.site_chain(
    "engineering",
    "vegetation_shading_survey",
    ("bp:shading_loss_bp", "bp:shading_allowance_bp", "day:surveyed_on", "int:rows_affected"),
    ("booked", "reviewed", "filed"),
)

FIREBREAK_CLEARANCE = declarations.site_chain(
    "ops",
    "firebreak_clearance",
    (
        "int:firebreak_metres",
        "int:firebreak_required_m",
        "day:cleared_on",
        "cents:clearance_cost_cents",
    ),
    ("open", "verified", "closed"),
)

INVASIVE_SPECIES_TREATMENT = declarations.site_chain(
    "engineering",
    "invasive_species_treatment",
    ("int:plants_treated", "int:plants_found", "day:treated_on", "text:species_ref"),
    ("open", "eradicated", "closed"),
)

HEDGEROW_TRIMMING = declarations.site_chain(
    "ops",
    "hedgerow_trimming",
    (
        "int:hedge_metres_trimmed",
        "int:hedge_metres_due",
        "day:trim_due_on",
        "cents:trimming_cost_cents",
    ),
    ("scheduled", "completed", "closed"),
)

TREE_CANOPY_ASSESSMENT = declarations.site_chain(
    "engineering",
    "tree_canopy_assessment",
    ("int:canopy_height_cm", "int:canopy_limit_cm", "day:assessed_on", "text:tree_ref"),
    ("booked", "passed", "filed"),
)

GROUND_COVER_SOWING = declarations.site_chain(
    "ops",
    "ground_cover_sowing",
    ("bp:cover_established_bp", "bp:cover_target_bp", "day:sown_on", "int:seed_kg"),
    ("draft", "accepted", "filed"),
)

EROSION_CONTROL_WORKS = declarations.site_chain(
    "engineering",
    "erosion_control_works",
    (
        "int:gullies_repaired",
        "int:gullies_identified",
        "day:repair_due_on",
        "cents:erosion_cost_cents",
    ),
    ("open", "certified", "closed"),
)

ENTITIES = (
    ARRAY_MOWING_ROUND,
    SHEEP_GRAZING_ROTATION,
    HERBICIDE_APPLICATION_RECORD,
    VEGETATION_SHADING_SURVEY,
    FIREBREAK_CLEARANCE,
    INVASIVE_SPECIES_TREATMENT,
    HEDGEROW_TRIMMING,
    TREE_CANOPY_ASSESSMENT,
    GROUND_COVER_SOWING,
    EROSION_CONTROL_WORKS,
)
