"""
Ecology enhancements: Hedgerows, ponds, bat boxes and wildflower strips deliver the
biodiversity the consent promised.
"""

from __future__ import annotations

from solarline import declarations

HEDGEROW_PLANTING = declarations.chain(
    "ops",
    name="hedgerow_planting",
    fields=declarations.field_spec(
        "ref:site_id:site", "int:length_m", "int:plants", "int:survival_bp", "day:planted_on"
    ),
    states=("planned", "planted", "established", "failed"),
    readonly_fields=("site_id", "length_m"),
    summary_fields=("site_id", "length_m", "plants", "survival_bp"),
    unique_fields=("site_id", "planted_on"),
)

POND_CREATION = declarations.chain(
    "engineering",
    name="pond_creation",
    fields=declarations.field_spec(
        "ref:site_id:site", "int:area_m2", "int:depth_mm", "int:liner_mm", "day:dug_on"
    ),
    states=("designed", "dug", "filled", "monitored"),
    readonly_fields=("site_id", "area_m2"),
    summary_fields=("site_id", "area_m2", "depth_mm", "liner_mm"),
    unique_fields=("site_id", "dug_on"),
)

BAT_BOX = declarations.chain(
    "ops",
    name="bat_box",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:box_ref",
        "int:height_m_x10",
        "int:minimum_height_m_x10",
        "day:installed_on",
    ),
    states=("installed", "inspected", "occupied", "removed"),
    readonly_fields=("site_id", "box_ref"),
    summary_fields=("site_id", "box_ref", "height_m_x10", "minimum_height_m_x10"),
    unique_fields=("box_ref",),
)

WILDFLOWER_STRIP = declarations.chain(
    "ops",
    name="wildflower_strip",
    fields=declarations.field_spec(
        "ref:site_id:site", "int:area_m2", "int:species_count", "int:minimum_species", "day:sown_on"
    ),
    states=("sown", "germinated", "flowering", "failed"),
    readonly_fields=("site_id", "area_m2"),
    summary_fields=("site_id", "area_m2", "species_count", "minimum_species"),
    unique_fields=("site_id", "sown_on"),
)

ENTITIES = (HEDGEROW_PLANTING, POND_CREATION, BAT_BOX, WILDFLOWER_STRIP)
