"""
Weather resilience: Snow, wind and hail loads are assessed against the mounting, and
storm damage is inspected before re-energising.
"""

from __future__ import annotations

from solarline import declarations

SNOW_LOAD_ASSESSMENT = declarations.chain(
    "engineering",
    name="snow_load_assessment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:design_snow_kg_m2",
        "int:module_rating_kg_m2",
        "int:drift_factor_bp",
        "day:assessed_on",
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "design_snow_kg_m2"),
    summary_fields=("site_id", "design_snow_kg_m2", "module_rating_kg_m2", "drift_factor_bp"),
    unique_fields=("site_id", "assessed_on"),
)

WIND_UPLIFT_TEST = declarations.chain(
    "engineering",
    name="wind_uplift_test",
    fields=declarations.field_spec(
        "ref:site_id:site", "day:tested_on", "int:applied_pa", "int:design_pa", "int:clamp_failures"
    ),
    states=("planned", "performed", "passed", "failed"),
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "applied_pa", "design_pa"),
    unique_fields=("site_id", "tested_on"),
)

HAIL_RESISTANCE_RECORD = declarations.chain(
    "engineering",
    name="hail_resistance_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:module_ref",
        "int:stone_mm",
        "int:required_mm",
        "int:cracked_cells",
    ),
    states=("recorded", "verified", "rejected"),
    readonly_fields=("site_id", "module_ref"),
    summary_fields=("site_id", "module_ref", "stone_mm", "required_mm"),
    unique_fields=("site_id", "module_ref"),
)

STORM_DAMAGE_INSPECTION = declarations.chain(
    "ops",
    name="storm_damage_inspection",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:storm_on",
        "int:damaged_modules",
        "int:isolated_strings",
        "day:inspected_on",
    ),
    states=("reported", "inspected", "cleared", "repairing"),
    readonly_fields=("site_id", "storm_on"),
    summary_fields=("site_id", "storm_on", "damaged_modules", "isolated_strings"),
    unique_fields=("site_id", "storm_on"),
)

ENTITIES = (SNOW_LOAD_ASSESSMENT, WIND_UPLIFT_TEST, HAIL_RESISTANCE_RECORD, STORM_DAMAGE_INSPECTION)
