"""
Weather resilience: Snow, wind and hail loads are assessed against the mounting, and
storm damage is inspected before re-energising.
"""

from __future__ import annotations

from solarline import declarations

SNOW_LOAD_ASSESSMENT = declarations.chain(
    "engineering",
    name="snow_load_assessment",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("design_snow_kg_m2", minimum=0),
        declarations.integer("module_rating_kg_m2", minimum=0),
        declarations.integer("drift_factor_bp", minimum=0),
        declarations.day("assessed_on"),
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "design_snow_kg_m2"),
    summary_fields=("site_id", "design_snow_kg_m2", "module_rating_kg_m2", "drift_factor_bp"),
    unique_fields=("site_id", "assessed_on"),
)

WIND_UPLIFT_TEST = declarations.chain(
    "engineering",
    name="wind_uplift_test",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("tested_on"),
        declarations.integer("applied_pa", minimum=0),
        declarations.integer("design_pa", minimum=0),
        declarations.integer("clamp_failures", minimum=0),
    ),
    states=("planned", "performed", "passed", "failed"),
    readonly_fields=("site_id", "tested_on"),
    summary_fields=("site_id", "tested_on", "applied_pa", "design_pa"),
    unique_fields=("site_id", "tested_on"),
)

HAIL_RESISTANCE_RECORD = declarations.chain(
    "engineering",
    name="hail_resistance_record",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("module_ref"),
        declarations.integer("stone_mm", minimum=0),
        declarations.integer("required_mm", minimum=0),
        declarations.integer("cracked_cells", minimum=0),
    ),
    states=("recorded", "verified", "rejected"),
    readonly_fields=("site_id", "module_ref"),
    summary_fields=("site_id", "module_ref", "stone_mm", "required_mm"),
    unique_fields=("site_id", "module_ref"),
)

STORM_DAMAGE_INSPECTION = declarations.chain(
    "ops",
    name="storm_damage_inspection",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("storm_on"),
        declarations.integer("damaged_modules", minimum=0),
        declarations.integer("isolated_strings", minimum=0),
        declarations.day("inspected_on"),
    ),
    states=("reported", "inspected", "cleared", "repairing"),
    readonly_fields=("site_id", "storm_on"),
    summary_fields=("site_id", "storm_on", "damaged_modules", "isolated_strings"),
    unique_fields=("site_id", "storm_on"),
)

ENTITIES = (SNOW_LOAD_ASSESSMENT, WIND_UPLIFT_TEST, HAIL_RESISTANCE_RECORD, STORM_DAMAGE_INSPECTION)
