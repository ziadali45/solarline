"""
Vegetation operations: Mowing, grazing and shading surveys keep growth clear of the
arrays.
"""

from __future__ import annotations

from solarline import declarations

ARRAY_MOWING_ROUND = declarations.chain(
    "ops",
    name="array_mowing_round",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:hectares_mown",
        "int:hectares_planned",
        "day:due_on",
        "cents:mowing_cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "hectares_mown"),
    summary_fields=("site_id", "hectares_mown", "hectares_planned", "due_on"),
    unique_fields=("site_id", "due_on"),
)

SHEEP_GRAZING_ROTATION = declarations.chain(
    "commercial",
    name="sheep_grazing_rotation",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:ewes_grazing",
        "int:ewes_agreed",
        "day:rotation_on",
        "text:paddock_ref",
    ),
    states=("planned", "confirmed", "closed"),
    readonly_fields=("site_id", "ewes_grazing"),
    summary_fields=("site_id", "ewes_grazing", "ewes_agreed", "rotation_on"),
    unique_fields=("site_id", "rotation_on"),
)

HERBICIDE_APPLICATION_RECORD = declarations.chain(
    "ops",
    name="herbicide_application_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:litres_applied",
        "int:litres_permitted",
        "day:sprayed_on",
        "text:chemical_ref",
    ),
    states=("drafted", "recorded", "filed"),
    readonly_fields=("site_id", "litres_applied"),
    summary_fields=("site_id", "litres_applied", "litres_permitted", "sprayed_on"),
    unique_fields=("site_id", "sprayed_on"),
)

VEGETATION_SHADING_SURVEY = declarations.chain(
    "engineering",
    name="vegetation_shading_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:shading_loss_bp",
        "bp:shading_allowance_bp",
        "day:surveyed_on",
        "int:rows_affected",
    ),
    states=("booked", "reviewed", "filed"),
    readonly_fields=("site_id", "shading_loss_bp"),
    summary_fields=("site_id", "shading_loss_bp", "shading_allowance_bp", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

FIREBREAK_CLEARANCE = declarations.chain(
    "ops",
    name="firebreak_clearance",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:firebreak_metres",
        "int:firebreak_required_m",
        "day:cleared_on",
        "cents:clearance_cost_cents",
    ),
    states=("open", "verified", "closed"),
    readonly_fields=("site_id", "firebreak_metres"),
    summary_fields=("site_id", "firebreak_metres", "firebreak_required_m", "cleared_on"),
    unique_fields=("site_id", "cleared_on"),
)

INVASIVE_SPECIES_TREATMENT = declarations.chain(
    "engineering",
    name="invasive_species_treatment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:plants_treated",
        "int:plants_found",
        "day:treated_on",
        "text:species_ref",
    ),
    states=("open", "eradicated", "closed"),
    readonly_fields=("site_id", "plants_treated"),
    summary_fields=("site_id", "plants_treated", "plants_found", "treated_on"),
    unique_fields=("site_id", "treated_on"),
)

HEDGEROW_TRIMMING = declarations.chain(
    "ops",
    name="hedgerow_trimming",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:hedge_metres_trimmed",
        "int:hedge_metres_due",
        "day:trim_due_on",
        "cents:trimming_cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "hedge_metres_trimmed"),
    summary_fields=("site_id", "hedge_metres_trimmed", "hedge_metres_due", "trim_due_on"),
    unique_fields=("site_id", "trim_due_on"),
)

TREE_CANOPY_ASSESSMENT = declarations.chain(
    "engineering",
    name="tree_canopy_assessment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:canopy_height_cm",
        "int:canopy_limit_cm",
        "day:assessed_on",
        "text:tree_ref",
    ),
    states=("booked", "passed", "filed"),
    readonly_fields=("site_id", "canopy_height_cm"),
    summary_fields=("site_id", "canopy_height_cm", "canopy_limit_cm", "assessed_on"),
    unique_fields=("site_id", "assessed_on"),
)

GROUND_COVER_SOWING = declarations.chain(
    "ops",
    name="ground_cover_sowing",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:cover_established_bp",
        "bp:cover_target_bp",
        "day:sown_on",
        "int:seed_kg",
    ),
    states=("draft", "accepted", "filed"),
    readonly_fields=("site_id", "cover_established_bp"),
    summary_fields=("site_id", "cover_established_bp", "cover_target_bp", "sown_on"),
    unique_fields=("site_id", "sown_on"),
)

EROSION_CONTROL_WORKS = declarations.chain(
    "engineering",
    name="erosion_control_works",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:gullies_repaired",
        "int:gullies_identified",
        "day:repair_due_on",
        "cents:erosion_cost_cents",
    ),
    states=("open", "certified", "closed"),
    readonly_fields=("site_id", "gullies_repaired"),
    summary_fields=("site_id", "gullies_repaired", "gullies_identified", "repair_due_on"),
    unique_fields=("site_id", "repair_due_on"),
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
