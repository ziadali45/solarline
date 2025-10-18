"""
Roofing and mounting substrate: The roof carries the array for decades: condition, load,
penetrations and membrane are surveyed before rails land.
"""

from __future__ import annotations

from solarline import declarations

ROOF_CONDITION_SURVEY = declarations.chain(
    "engineering",
    name="roof_condition_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:surveyed_on",
        "enum:covering:membrane|metal|tile|slate",
        "int:remaining_life_years",
        "int:defect_count",
        "enum:verdict:sound|repairable|unsound",
    ),
    states=("commissioned", "surveyed", "issued"),
    readonly_fields=("site_id", "surveyed_on"),
    summary_fields=("site_id", "surveyed_on", "covering", "remaining_life_years"),
    unique_fields=("site_id", "surveyed_on"),
)

ROOF_LOAD_ASSESSMENT = declarations.chain(
    "engineering",
    name="roof_load_assessment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:dead_load_kg_m2",
        "int:snow_load_kg_m2",
        "int:capacity_kg_m2",
        "text:engineer",
    ),
    states=("draft", "checked", "approved", "superseded"),
    readonly_fields=("site_id", "dead_load_kg_m2"),
    summary_fields=("site_id", "dead_load_kg_m2", "snow_load_kg_m2", "capacity_kg_m2"),
    unique_fields=("site_id", "engineer"),
)

PENETRATION_DETAIL = declarations.chain(
    "engineering",
    name="penetration_detail",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:detail_ref",
        "int:penetration_count",
        "int:sealed_count",
        "enum:seal_kind:flashing|boot|clamp",
    ),
    states=("designed", "installed", "sealed", "inspected"),
    readonly_fields=("site_id", "detail_ref"),
    summary_fields=("site_id", "detail_ref", "penetration_count", "sealed_count"),
    unique_fields=("site_id", "detail_ref"),
)

MEMBRANE_INSPECTION = declarations.chain(
    "ops",
    name="membrane_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:inspected_on",
        "int:blister_count",
        "int:seam_failures",
        "day:next_due_on",
    ),
    states=("scheduled", "inspected", "closed"),
    readonly_fields=("site_id", "inspected_on"),
    summary_fields=("site_id", "inspected_on", "blister_count", "seam_failures"),
    unique_fields=("site_id", "inspected_on"),
)

ENTITIES = (ROOF_CONDITION_SURVEY, ROOF_LOAD_ASSESSMENT, PENETRATION_DETAIL, MEMBRANE_INSPECTION)
