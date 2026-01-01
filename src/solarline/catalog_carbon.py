"""
Carbon accounting: Avoided emissions are claimed only from metered generation, and
embodied carbon is stated per module batch.
"""

from __future__ import annotations

from solarline import declarations

CARBON_INVENTORY = declarations.chain(
    "engineering",
    name="carbon_inventory",
    fields=declarations.field_spec(
        "ref:site_id:site", "int:year", "int:scope1_kg", "int:scope2_kg", "int:scope3_kg"
    ),
    states=("draft", "verified", "published"),
    readonly_fields=("site_id", "year"),
    summary_fields=("site_id", "year", "scope1_kg", "scope2_kg"),
    unique_fields=("site_id", "year"),
)

EMBODIED_CARBON_RECORD = declarations.chain(
    "engineering",
    name="embodied_carbon_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "text:batch_ref",
        "int:module_count",
        "int:kg_per_module",
        "int:declared_total_kg",
    ),
    states=("declared", "checked", "accepted"),
    readonly_fields=("site_id", "batch_ref"),
    summary_fields=("site_id", "batch_ref", "module_count", "kg_per_module"),
    unique_fields=("batch_ref",),
)

OFFSET_RETIREMENT = declarations.chain(
    "commercial",
    name="offset_retirement",
    fields=declarations.field_spec(
        "ref:site_id:site", "text:registry_ref", "int:tonnes", "day:retired_on", "text:beneficiary"
    ),
    states=("purchased", "retired", "cancelled"),
    readonly_fields=("site_id", "registry_ref"),
    summary_fields=("site_id", "registry_ref", "tonnes", "retired_on"),
    unique_fields=("registry_ref",),
)

AVOIDED_EMISSIONS_STATEMENT = declarations.chain(
    "engineering",
    name="avoided_emissions_statement",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:period_start",
        "int:generation_mwh",
        "int:grid_factor_kg_per_mwh",
        "int:avoided_kg",
    ),
    states=("draft", "issued", "superseded"),
    readonly_fields=("site_id", "period_start"),
    summary_fields=("site_id", "period_start", "generation_mwh", "grid_factor_kg_per_mwh"),
    unique_fields=("site_id", "period_start"),
)

ENTITIES = (
    CARBON_INVENTORY,
    EMBODIED_CARBON_RECORD,
    OFFSET_RETIREMENT,
    AVOIDED_EMISSIONS_STATEMENT,
)
