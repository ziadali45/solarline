"""
Roofing and mounting substrate: The roof carries the array for decades: condition, load,
penetrations and membrane are surveyed before rails land.
"""

from __future__ import annotations

from solarline import declarations

ROOF_CONDITION_SURVEY = declarations.chain(
    "engineering",
    name="roof_condition_survey",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("surveyed_on"),
        declarations.enum("covering", ("membrane", "metal", "tile", "slate")),
        declarations.integer("remaining_life_years", minimum=0),
        declarations.integer("defect_count", minimum=0),
        declarations.enum("verdict", ("sound", "repairable", "unsound")),
    ),
    states=("commissioned", "surveyed", "issued"),
    readonly_fields=("site_id", "surveyed_on"),
    summary_fields=("site_id", "surveyed_on", "covering", "remaining_life_years"),
    unique_fields=("site_id", "surveyed_on"),
)

ROOF_LOAD_ASSESSMENT = declarations.chain(
    "engineering",
    name="roof_load_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("dead_load_kg_m2", minimum=0),
        declarations.integer("snow_load_kg_m2", minimum=0),
        declarations.integer("capacity_kg_m2", minimum=0),
        declarations.text("engineer"),
    ),
    states=("draft", "checked", "approved", "superseded"),
    readonly_fields=("site_id", "dead_load_kg_m2"),
    summary_fields=("site_id", "dead_load_kg_m2", "snow_load_kg_m2", "capacity_kg_m2"),
    unique_fields=("site_id", "engineer"),
)

PENETRATION_DETAIL = declarations.chain(
    "engineering",
    name="penetration_detail",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("detail_ref"),
        declarations.integer("penetration_count", minimum=0),
        declarations.integer("sealed_count", minimum=0),
        declarations.enum("seal_kind", ("flashing", "boot", "clamp")),
    ),
    states=("designed", "installed", "sealed", "inspected"),
    readonly_fields=("site_id", "detail_ref"),
    summary_fields=("site_id", "detail_ref", "penetration_count", "sealed_count"),
    unique_fields=("site_id", "detail_ref"),
)

MEMBRANE_INSPECTION = declarations.chain(
    "ops",
    name="membrane_inspection",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("inspected_on"),
        declarations.integer("blister_count", minimum=0),
        declarations.integer("seam_failures", minimum=0),
        declarations.day("next_due_on"),
    ),
    states=("scheduled", "inspected", "closed"),
    readonly_fields=("site_id", "inspected_on"),
    summary_fields=("site_id", "inspected_on", "blister_count", "seam_failures"),
    unique_fields=("site_id", "inspected_on"),
)

ENTITIES = (ROOF_CONDITION_SURVEY, ROOF_LOAD_ASSESSMENT, PENETRATION_DETAIL, MEMBRANE_INSPECTION)
